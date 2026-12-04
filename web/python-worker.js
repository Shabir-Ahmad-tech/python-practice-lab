function pythonWorker() {
  const indexURL = 'https://cdn.jsdelivr.net/pyodide/v0.28.3/full/';
  let runtime;

  self.onmessage = async ({ data }) => {
    let globals;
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
      postMessage({ output, success: true });
    } catch (error) {
      postMessage({ output, success: false, startup: !started, error: String(error).slice(-4500) });
    } finally {
      globals?.destroy();
    }
  };
}
