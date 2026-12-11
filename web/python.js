// Runs the learner's code. Python lives in a sandboxed frame (runner.html) that cannot see this page.

const channel = 'python-practice-lab';   // also in runner.js
const pythonFiles = 'https://cdn.jsdelivr.net/pyodide/v0.28.3/full/';   // also in python-worker.js
let frame;
let frameReady;
let activeRun;
let runId = 0;

function prepareFrame() {
  if (frame) return frameReady;
  frame = document.createElement('iframe');
  frame.title = 'Python execution sandbox';
  frame.className = 'runner-frame';
  frame.setAttribute('sandbox', 'allow-scripts');
  frame.src = '/runner.html';
  frameReady = new Promise((resolve, reject) => {
    const current = frame;
    const timer = setTimeout(() => {
      removeEventListener('message', ready);
      current.remove();
      if (frame === current) frame = null;
      reject(new Error('The Python sandbox did not load. Try again.'));
    }, 8000);
    function ready(event) {
      if (event.source !== current.contentWindow || event.data?.channel !== channel || !event.data.frameReady) return;
      clearTimeout(timer);
      removeEventListener('message', ready);
      resolve();
    }
    addEventListener('message', ready);
  });
  document.body.append(frame);
  return frameReady;
}

// Stops the program that is running, if any.
export function cancel(message) {
  if (!activeRun) return;
  frame?.contentWindow.postMessage({ channel, cancel: true }, '*');
  clearTimeout(activeRun.timer);
  activeRun.reject(new Error(message));
  activeRun = null;
}

// Resolves with the output, checks, and chart, or rejects if the run was stopped.
export function execute(run) {
  cancel('Run replaced.');
  return new Promise((resolve, reject) => {
    const id = ++runId;
    activeRun = { id, resolve, reject, timer: setTimeout(() => cancel('Python took too long to start. Try again.'), 90000) };
    prepareFrame().then(() => {
      if (activeRun?.id === id) frame.contentWindow.postMessage({ channel, id, run }, '*');
    }).catch(error => { if (activeRun?.id === id) cancel(error.message); });
  });
}

// Starts Python in the background when a lesson opens, so it is usually ready before Run is pressed.
export function warm(packages) {
  if (navigator.connection?.saveData) return;
  const begin = () => prepareFrame().then(() => frame.contentWindow.postMessage({ channel, warm: true, packages }, '*')).catch(() => {});
  if (window.requestIdleCallback) requestIdleCallback(begin, { timeout: 1500 });
  else setTimeout(begin, 300);
}

// The sandbox cannot use the browser cache, so it asks the page for Python's files. Only files
// from that one folder are fetched, and the page never runs them.
async function downloadForSandbox({ key, url, integrity }) {
  const target = frame.contentWindow;
  let body = null;
  let type = '';
  try {
    if (!new URL(url).href.startsWith(pythonFiles)) throw new Error('Not a Python file.');
    const response = await fetch(url, { credentials: 'omit', ...(integrity ? { integrity } : {}) });
    if (response.ok) {
      type = response.headers.get('Content-Type') || 'application/octet-stream';
      body = await response.arrayBuffer();
    }
  } catch {}
  target.postMessage({ channel, downloaded: { key, body, type } }, '*', body ? [body] : []);
}

addEventListener('message', ({ source, data }) => {
  if (!source || source !== frame?.contentWindow || data?.channel !== channel) return;
  if (data.download) { void downloadForSandbox(data.download); return; }
  if (!activeRun || data.id !== activeRun.id) return;
  clearTimeout(activeRun.timer);
  if (data.ready) {
    activeRun.timer = setTimeout(() => cancel('Execution stopped after 8 seconds. Check for an infinite loop.'), 8000);
  } else {
    activeRun.resolve(data);
    activeRun = null;
  }
});
