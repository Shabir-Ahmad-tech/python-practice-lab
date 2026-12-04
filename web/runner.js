let worker;

function send(data) {
  parent.postMessage({ channel: 'python-practice-lab', ...data }, '*');
}

function stop() {
  worker?.terminate();
  worker = null;
}

addEventListener('message', event => {
  if (event.source !== parent || event.data?.channel !== 'python-practice-lab') return;
  const { id, run, cancel } = event.data;
  if (cancel) {
    stop();
    return;
  }
  if (!run) return;
  if (!worker) {
    const url = URL.createObjectURL(new Blob([`(${pythonWorker.toString()})()`], { type: 'application/javascript' }));
    worker = new Worker(url);
    URL.revokeObjectURL(url);
  }
  worker.onmessage = ({ data }) => send({ id, ...data });
  worker.onerror = () => {
    send({ id, success: false, error: 'Python could not start. Check your connection and try again.' });
    stop();
  };
  worker.postMessage(run);
});

send({ frameReady: true });
