let worker;

function send(data) {
  parent.postMessage({ channel: 'python-practice-lab', ...data }, '*');
}

function stop() {
  worker?.terminate();
  worker = null;
}

function start(id, run) {
  const reused = Boolean(worker);
  if (!worker) {
    const url = URL.createObjectURL(new Blob([`(${pythonWorker.toString()})()`], { type: 'application/javascript' }));
    worker = new Worker(url);
    URL.revokeObjectURL(url);
  }
  worker.onmessage = ({ data }) => {
    // An earlier run can break Python in a way that only shows now, before this code has started.
    // Run it again in a new worker. A worker that is new already really could not load.
    if (data.startup && reused) {
      stop();
      start(id, run);
      return;
    }
    send({ id, ...data });
    if (data.crashed || data.startup) stop();
  };
  worker.onerror = () => {
    send({ id, success: false, error: 'Python could not start. Check your connection and try again.' });
    stop();
  };
  worker.postMessage(run);
}

addEventListener('message', event => {
  if (event.source !== parent || event.data?.channel !== 'python-practice-lab') return;
  const { id, run, cancel } = event.data;
  if (cancel) stop();
  else if (run) start(id, run);
});

send({ frameReady: true });
