function pythonWorker() {
  const indexURL = 'https://cdn.jsdelivr.net/pyodide/v0.28.3/full/';
  let runtime;

  self.onmessage = async ({ data }) => {
    let globals;
    let pyplot;
    let started = false;
    let output = '';
    const append = line => {
      if (output.length < 16000) output += `${String(line).slice(0, 16000 - output.length)}\n`;
    };
    try {
      if (!runtime) {
        importScripts(`${indexURL}pyodide.js`);
        runtime = await loadPyodide({ indexURL });
      }
      if (data.packages?.length) await runtime.loadPackage(data.packages);
      if (data.packages?.includes('matplotlib')) {
        runtime.runPython('import matplotlib; matplotlib.use("Agg")');
        pyplot = runtime.pyimport('matplotlib.pyplot');
        pyplot.close('all');
      }
      for (const [name, contents] of Object.entries(data.files || {})) {
        runtime.FS.writeFile(name, contents);
      }
      const inputs = data.input ? data.input.split('\n') : [];
      runtime.setStdin({ stdin: () => inputs.shift() ?? null, isatty: false });
      runtime.setStdout({ batched: append });
      runtime.setStderr({ batched: append });
      globals = runtime.runPython("{'__name__': '__main__'}");
      started = true;
      postMessage({ ready: true });
      let traceData = null;
      if (data.trace) {
        globals.set('__student_code__', data.code);
        const rawTrace = runtime.runPython(`
def _run_traced(code):
    import sys, io, json, contextlib
    frames = []
    buf = io.StringIO()
    limit = 260
    truncated = False

    def safe_val(v, depth=0):
        if depth > 1:
            return repr(v)[:40]
        if v is None or isinstance(v, (bool, int, float)):
            return v
        if isinstance(v, str):
            return v[:40]
        if isinstance(v, (list, tuple)):
            return {'__seq__': type(v).__name__, 'items': [safe_val(x, depth + 1) for x in v[:16]]}
        if isinstance(v, dict):
            return {'__dict__': [[str(k)[:24], safe_val(val, depth + 1)] for k, val in list(v.items())[:10]]}
        return repr(v)[:40]

    def snap(frame):
        out = {}
        for k, v in frame.f_locals.items():
            if k.startswith('__') or callable(v) or type(v).__name__ == 'module':
                continue
            out[k] = safe_val(v)
        return out

    def tracer(frame, event, arg):
        nonlocal truncated
        if frame.f_code.co_filename != '<student>':
            return None
        if event in ('line', 'return'):
            if len(frames) >= limit:
                truncated = True
                return None
            frames.append({
                'line': frame.f_lineno,
                'event': event,
                'locals': snap(frame),
                'stdout': buf.getvalue()[:4000],
            })
        return tracer

    compiled = compile(code, '<student>', 'exec')
    scope = {'__name__': '__main__'}
    with contextlib.redirect_stdout(buf):
        sys.settrace(tracer)
        try:
            exec(compiled, scope)
        finally:
            sys.settrace(None)
    steps = []
    for i in range(len(frames) - 1):
        steps.append({
            'line': frames[i]['line'],
            'locals': frames[i + 1]['locals'],
            'stdout': frames[i + 1]['stdout'],
        })
    return json.dumps({'steps': steps, 'output': buf.getvalue(), 'truncated': truncated})

_run_traced(__student_code__)
`, { globals });
        traceData = JSON.parse(rawTrace);
        output = traceData.output || '';
      } else {
        const result = await runtime.runPythonAsync(data.code, { globals });
        if (result && typeof result.destroy === 'function') result.destroy();
      }
      let plot;
      if (pyplot) {
        plot = runtime.runPython(`
def _capture_chart():
    import base64
    from io import BytesIO
    from matplotlib import pyplot as plt

    if not plt.get_fignums():
        return None
    figure = plt.gcf()
    width, height = figure.get_size_inches()
    if width <= 0 or height <= 0:
        return None
    dpi = min(100, 840 / width, 560 / height)
    with BytesIO() as buffer:
        figure.savefig(buffer, format="png", dpi=dpi)
        return base64.b64encode(buffer.getvalue()).decode("ascii")

_capture_chart()
`);
      }
      postMessage({ output, plot, trace: traceData?.steps, truncated: traceData?.truncated, success: true });
    } catch (error) {
      postMessage({ output, success: false, startup: !started, error: String(error).slice(-4500) });
    } finally {
      if (pyplot) {
        pyplot.close('all');
        pyplot.destroy();
      }
      globals?.destroy();
    }
  };
}
