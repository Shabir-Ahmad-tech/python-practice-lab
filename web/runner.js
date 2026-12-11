let worker;
let job;

function send(data) {
  parent.postMessage({ channel: 'python-practice-lab', ...data }, '*');
}

function stop() {
  worker?.terminate();
  worker = null;
  job = null;
}

function open() {
  const url = URL.createObjectURL(new Blob([`(${pythonWorker.toString()})()`], { type: 'application/javascript' }));
  worker = new Worker(url);
  URL.revokeObjectURL(url);
  worker.onmessage = ({ data }) => {
    // This sandbox has no browser cache of its own, so the page downloads Python's files for it.
    if (data.download) { send({ download: data.download }); return; }
    if (!job) return;
    // An earlier run can break Python in a way that only shows now, before this code has started.
    // Run it again in a new worker. A worker that is new already really could not load.
    if (data.startup && job.reused) {
      const { id, run } = job;
      stop();
      start(id, run);
      return;
    }
    send({ id: job.id, ...data });
    if (data.crashed || data.startup) stop();
  };
  worker.onerror = () => {
    if (job) send({ id: job.id, success: false, error: 'Python could not start. Check your connection and try again.' });
    stop();
  };
}

function start(id, run) {
  const reused = Boolean(worker);
  if (!worker) open();
  job = { id, run, reused };
  worker.postMessage(run);
}

// Gets Python ready before the learner presses Run. If it fails, the first run tries again.
function warm(packages) {
  if (!worker) open();
  worker.postMessage({ warm: true, packages });
}

addEventListener('message', event => {
  if (event.source !== parent || event.data?.channel !== 'python-practice-lab') return;
  const { id, run, cancel, downloaded } = event.data;
  if (cancel) stop();
  else if (run) start(id, run);
  else if (event.data.warm) warm(event.data.packages);
  else if (downloaded) worker?.postMessage({ downloaded }, downloaded.body ? [downloaded.body] : []);
});

send({ frameReady: true });
