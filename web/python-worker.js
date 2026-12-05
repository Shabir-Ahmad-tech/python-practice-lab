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
      const result = await runtime.runPythonAsync(data.code, { globals });
      if (result && typeof result.destroy === 'function') result.destroy();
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
      postMessage({ output, plot, success: true });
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
