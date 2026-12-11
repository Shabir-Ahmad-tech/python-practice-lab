function pythonWorker() {
  const indexURL = 'https://cdn.jsdelivr.net/pyodide/v0.28.3/full/';
  let runtime;
  let starting;

  // The page fetches Python's files, so the browser keeps them between visits. Anything the page
  // cannot provide is fetched from here as usual.
  const fetchDirectly = self.fetch.bind(self);
  const downloads = new Map();
  self.fetch = (resource, options) => {
    const url = new URL(resource.url ?? resource, indexURL).href;
    if (!url.startsWith(indexURL)) return fetchDirectly(resource, options);
    return new Promise(resolve => {
      const key = Math.random().toString(36).slice(2);
      downloads.set(key, resolve);
      postMessage({ download: { key, url, integrity: options?.integrity } });
    }).then(({ body, type }) => body ? new Response(body, { headers: { 'Content-Type': type } }) : fetchDirectly(resource, options));
  };

  function start() {
    starting ??= (async () => {
      importScripts(`${indexURL}pyodide.js`);
      runtime = await loadPyodide({ indexURL });
    })().catch(error => { starting = null; throw error; });
    return starting;
  }

  // Step checks run after the learner's code, in the same namespace. Each check is a Python
  // expression that must be true; the helpers below let a check look at the output, the
  // learner's variables, and the shape of the code (for example, "did you call len()?").
  // curriculum/author/build.py runs this exact text to verify every exercise.
  const CHECKS = String.raw`
# CHECKS-BEGIN
import ast as _ast
import io as _io
import re as _re
import tokenize as _tokenize


def _checks_env(ns, source, output):
    try:
        tree = _ast.parse(source)
    except SyntaxError:
        tree = _ast.parse('')
    nodes = list(_ast.walk(tree))
    # The learner's code with comments cut out, so a check never matches a comment.
    rows = source.splitlines(True)
    try:
        for token in _tokenize.generate_tokens(_io.StringIO(source).readline):
            if token.type == _tokenize.COMMENT:
                row, column = token.start
                line = rows[row - 1]
                rows[row - 1] = line[:column] + ('\n' if line.endswith('\n') else '')
    except (_tokenize.TokenError, IndentationError, SyntaxError):
        pass
    code = ''.join(rows)
    called = set()
    for node in nodes:
        if isinstance(node, _ast.Call):
            target = node.func
            if isinstance(target, _ast.Name):
                called.add(target.id)
            elif isinstance(target, _ast.Attribute):
                called.add(target.attr)
    defined = {node.name for node in nodes if isinstance(node, (_ast.FunctionDef, _ast.AsyncFunctionDef, _ast.ClassDef))}
    kinds = {type(node).__name__ for node in nodes}
    text = output.strip()

    def var(name, default=None):
        return ns.get(name, default)

    def call(name, *args, **kwargs):
        # Call one of the learner's functions without letting its prints leak into the page.
        import contextlib
        with contextlib.redirect_stdout(_io.StringIO()):
            return ns[name](*args, **kwargs)

    def printed(name, *args, **kwargs):
        # What a learner's function prints when called.
        import contextlib
        buffer = _io.StringIO()
        with contextlib.redirect_stdout(buffer):
            ns[name](*args, **kwargs)
        return buffer.getvalue().strip()

    return {
        'ns': ns, 'source': source, 'code': code, 'output': text,
        'lines': [line.strip() for line in text.splitlines()],
        'var': var, 'call': call, 'printed': printed,
        'calls': lambda name: name in called,
        'defines': lambda name: name in defined,
        'uses': lambda node_type: node_type in kinds,
        'has': lambda pattern: _re.search(pattern, code) is not None,
        'count': lambda pattern: len(_re.findall(pattern, code)),
        'isclose': lambda a, b, tol=1e-6: abs(a - b) <= tol,
    }


def _run_checks(ns, source, output, checks):
    env = _checks_env(ns, source, output)
    results = []
    for expression in checks:
        try:
            results.append(bool(eval(expression, dict(env))))
        except Exception:
            results.append(False)
    return results
# CHECKS-END
`;

  // "Step through" records the learner's program while it runs: the next line, the variables in
  // every active function, and how much has been printed. stepper.js replays the recording.
  // Nothing here calls the learner's own methods, so watching a program cannot change it.
  const TRACER = String.raw`
import ast, collections, dis, enum, json, sys, types

MAX_STEPS, MAX_SIZE = 500, 2_500_000
MAX_ITEMS, MAX_NAMES, MAX_DEPTH, MAX_TEXT, MAX_FRAMES = 16, 30, 4, 80, 8
PLAIN = (int, float, complex, str, bytes, bool, type(None), range)


class TooLong(BaseException):
    """Ends a program that has been recorded for long enough, such as an endless loop."""


def clip(text):
    return text if len(text) <= MAX_TEXT else text[:MAX_TEXT - 1] + '…'


def plain(value):
    try:
        if type(value) in (str, bytes) and len(value) > MAX_TEXT:
            return clip(repr(value[:MAX_TEXT]))
        return clip(repr(value))
    except Exception:
        return f'<{type(value).__name__}>'


def attributes(value):
    found = {}
    for kind in reversed(type(value).__mro__):
        slots = kind.__dict__.get('__slots__', ())
        for name in (slots,) if isinstance(slots, str) else slots:
            try:
                found[name] = object.__getattribute__(value, name)
            except AttributeError:
                pass
    try:
        found.update(object.__getattribute__(value, '__dict__'))
    except AttributeError:
        pass
    found.pop('__dict__', None)
    found.pop('__weakref__', None)
    return found


def describe(value, ids, depth=0, above=()):
    """A value as text, or as a box with its parts. Boxes with the same id are the same object."""
    kind = type(value)
    if kind in PLAIN:
        return plain(value)
    if isinstance(value, enum.Enum):
        return f'{kind.__name__}.{value._name_}'
    if isinstance(value, type):
        return f'class {value.__name__}'
    if isinstance(value, (types.FunctionType, types.BuiltinFunctionType, types.MethodType)):
        return f'function {value.__name__}'
    learners = kind.__module__ == '__main__'
    if isinstance(value, dict):
        shape, size, parts = 'dict', dict.__len__(value), dict.items(value)
    elif isinstance(value, list):
        shape, size, parts = 'list', list.__len__(value), list.__iter__(value)
    elif isinstance(value, tuple):
        shape, size, parts = 'tuple', tuple.__len__(value), tuple.__iter__(value)
        fields = getattr(kind, '_fields', None)
        if fields:
            shape, parts = 'object', zip(fields, parts)
    elif isinstance(value, collections.deque):
        shape, size, parts = 'deque', len(value), collections.deque.__iter__(value)
    elif isinstance(value, (set, frozenset)):
        base = set if isinstance(value, set) else frozenset
        shape, size, parts = 'set', base.__len__(value), base.__iter__(value)
    elif learners:
        found = attributes(value)
        if isinstance(value, BaseException) and value.args:
            found.setdefault('args', value.args)
        shape, size, parts = 'object', len(found), found.items()
    else:
        return plain(value)
    key = id(value)
    if key in above or depth >= MAX_DEPTH:
        return '(itself)' if key in above else '…'
    above = (*above, key)
    items = []
    for part in parts:
        if len(items) == MAX_ITEMS:
            break
        if shape in ('dict', 'object'):
            name, part = part
            label = str(name) if shape == 'object' else name
            label = clip(label) if shape == 'object' else (
                plain(name) if type(name) in PLAIN else flat(name))
            items.append([label, describe(part, ids, depth + 1, above)])
        else:
            items.append(describe(part, ids, depth + 1, above))
    box = {'kind': shape, 'name': kind.__name__, 'size': size, 'items': items}
    if not isinstance(value, (tuple, frozenset)):
        box['id'] = ids.setdefault(key, len(ids) + 1)
    return box


def flat(value):
    if type(value) is tuple:
        return clip('(' + ', '.join(flat(part) for part in value[:MAX_ITEMS]) + (',)' if len(value) == 1 else ')'))
    return plain(value) if type(value).__module__ != '__main__' else f'<{type(value).__name__}>'


def comprehensions(source):
    """(whole range, range of the first iterable, names of the loop variables) for each one."""
    def span(node):
        return (node.lineno, node.col_offset), (node.end_lineno, node.end_col_offset)
    try:
        tree = ast.parse(source)
    except (SyntaxError, ValueError):
        return []
    return [(*span(node), *span(node.generators[0].iter),
             {item.id for item in ast.walk(node) if isinstance(item, ast.Name) and isinstance(item.ctx, ast.Store)})
            for node in ast.walk(tree) if isinstance(node, (ast.ListComp, ast.SetComp, ast.DictComp))]


class Recorder:
    def __init__(self, ns, source, printed):
        self.ns, self.printed = ns, printed
        self.last_line = len(source.splitlines())
        self.comprehensions, self.positions = comprehensions(source), {}
        self.hidden = set(ns)
        self.steps, self.size, self.truncated = [], 0, False
        self.error, self.unwinding, self.fresh = None, False, False

    def visible(self, names, top):
        for name, value in names.items():
            if name.startswith('__') or name == '.0' or (top and name in self.hidden):
                continue
            if isinstance(value, types.ModuleType):
                continue
            if isinstance(value, (type, types.FunctionType, types.BuiltinFunctionType)) and (
                    top or getattr(value, '__module__', None) != '__main__' or value.__name__ == name):
                continue
            yield name, value

    def mine(self, frame):
        return frame.f_globals is self.ns and frame.f_code.co_filename == '<exec>'

    def loop_names(self, frame):
        """The loop variables of the comprehension that this frame is in the middle of, or None."""
        code = frame.f_code
        if code not in self.positions:
            self.positions[code] = list(code.co_positions())
        line, end_line, column, end_column = self.positions[code][frame.f_lasti // 2]
        if None in (line, end_line, column, end_column):
            return None
        start, end = (line, column), (end_line, end_column)
        for first, last, iter_first, iter_last, names in self.comprehensions:
            if first <= start and end <= last and not (iter_first <= start and end <= iter_last):
                return names
        return None

    def variables(self, frame):
        # In the middle of a comprehension, Python 3.13 can return garbage for a loop variable
        # that an inner function also uses. Do not read it.
        unsafe = (self.loop_names(frame) or set()) & {*frame.f_code.co_cellvars}
        found = frame.f_locals
        return {name: found[name] for name in found.keys() if name not in unsafe} if unsafe else dict(found)

    def record(self, frame, event, **extra):
        frames, current = [], frame
        while current is not None:
            if self.mine(current) and current.f_code.co_name != '<module>' and current.f_code.co_flags & 1:
                frames.append(current)
            current = current.f_back
        ids, shown = {}, []
        skipped = max(0, len(frames) - MAX_FRAMES)
        for item in [None, *reversed(frames[:MAX_FRAMES])]:
            names = dict(self.ns) if item is None else self.variables(item)
            variables = []
            for name, value in self.visible(names, item is None):
                if len(variables) == MAX_NAMES:
                    break
                variables.append([name, describe(value, ids)])
            title = '' if item is None else item.f_code.co_qualname.replace('<locals>.', '')
            shown.append({'title': title, 'vars': variables})
        step = json.dumps({'event': event, 'line': frame.f_lineno, 'frames': shown, 'skipped': skipped,
                           'depth': len(frames), 'printed': self.printed(), **extra})
        self.steps.append(step)
        self.size += len(step)
        if len(self.steps) >= MAX_STEPS or self.size > MAX_SIZE:
            self.truncated = True
            raise TooLong

    def trace(self, frame, event, value):
        code = frame.f_code
        if not self.mine(frame) or self.truncated:
            return None
        if code.co_name != '<module>' and (code.co_name.startswith('<') or not code.co_flags & 1):
            return None  # a lambda, a generator expression, or the body of a class
        if event == 'call':
            self.fresh = code.co_name != '<module>' and frame.f_lasti <= 4
        elif event == 'line':
            self.unwinding = False
            if frame.f_lineno > self.last_line or self.loop_names(frame) is not None:
                return self.trace
            self.record(frame, 'call' if self.fresh else 'line')
            self.fresh = False
        elif event == 'exception':
            kind, error, _ = value
            if error is not self.error and not issubclass(kind, (GeneratorExit, TooLong)):
                try:
                    text = f'{kind.__name__}: {error}' if str(error) else kind.__name__
                except Exception:
                    text = kind.__name__
                self.record(frame, 'error', text=clip(text))
            self.error, self.unwinding = error, True
        elif event == 'return' and not self.unwinding:
            if code.co_name == '<module>':
                return None
            paused = dis.opname[code.co_code[frame.f_lasti]] == 'YIELD_VALUE'
            if paused and code.co_flags & 0x80:
                return self.trace  # a coroutine that waits
            self.record(frame, 'yield' if paused else 'return', value=describe(value, {}))
        return self.trace

    def start(self):
        sys.settrace(self.trace)

    def stop(self, finished):
        sys.settrace(None)
        self.error = None
        if self.truncated and sys.monitoring.get_tool(sys.monitoring.PROFILER_ID):
            sys.monitoring.free_tool_id(sys.monitoring.PROFILER_ID)  # stopped before it was switched off
        if finished and not self.truncated:
            ids = {}
            shown = [[name, describe(value, ids)] for name, value in self.visible(dict(self.ns), True)][:MAX_NAMES]
            self.steps.append(json.dumps({'event': 'end', 'line': 0, 'skipped': 0, 'depth': 0,
                                          'frames': [{'title': '', 'vars': shown}], 'printed': self.printed()}))
        return f'{{"truncated": {json.dumps(self.truncated)}, "steps": [{",".join(self.steps)}]}}'

Recorder
`;

  self.onmessage = async ({ data }) => {
    if (data.downloaded) {
      downloads.get(data.downloaded.key)?.(data.downloaded);
      downloads.delete(data.downloaded.key);
      return;
    }
    if (data.warm) {
      try {
        await start();
        if (data.packages?.length) await runtime.loadPackage(data.packages);
      } catch { /* the first run tries again and reports the problem */ }
      return;
    }
    let globals;
    let pyplot;
    let started = false;
    let recorder;
    let output = '';
    const append = line => {
      if (output.length < 16000) output += `${String(line).slice(0, 16000 - output.length)}\n`;
    };
    // Batched output only arrives on a newline or a flush. Without this, text printed with
    // end="" is lost here and turns up at the start of the next run.
    const flush = () => runtime.runPython(`
import os, sys
sys.stdout, sys.stderr = sys.__stdout__, sys.__stderr__  # in case the code replaced them
sys.stdout.flush()
sys.stderr.flush()
os.fsync(1)
os.fsync(2)
`, { globals: runtime.runPython('{}') });
    try {
      await start();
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
      if (data.trace) {
        // Every write arrives at once here, so each step knows exactly what has been printed.
        const decoder = new TextDecoder();
        const write = bytes => {
          if (output.length < 16000) output += decoder.decode(bytes, { stream: true });
          return bytes.length;
        };
        runtime.setStdout({ write });
        runtime.setStderr({ write });
        const streams = runtime.runPython('import sys; (sys.__stdout__.flush, sys.__stderr__.flush)', { globals: runtime.runPython('{}') });
        const [flushOut, flushError] = streams.toJs();
        const Recorder = runtime.runPython(TRACER, { globals: runtime.runPython('{}') });
        recorder = Recorder(globals, data.code, () => { flushOut(); flushError(); return output.length; });
      }
      started = true;
      postMessage({ ready: true });
      if (recorder) recorder.start();
      const result = await runtime.runPythonAsync(recorder ? `${data.code}\npass` : data.code, { globals });
      if (result && typeof result.destroy === 'function') result.destroy();
      if (recorder) {
        postMessage({ trace: recorder.stop(true), output, success: true });
        return;
      }
      flush();
      let checks;
      const printed = output;
      if (data.checks?.length) {
        const helpers = runtime.runPython(`${CHECKS}\n_run_checks`, { globals: runtime.runPython('{}') });
        const outcome = helpers(globals, data.code, output, runtime.toPy(data.checks));
        checks = outcome.toJs();
        outcome.destroy();
        helpers.destroy();
        // Checks call the learner's functions again; do not show what those calls print.
        flush();
        output = printed;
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
      postMessage({ output, plot, checks, success: true });
    } catch (error) {
      if (started) {
        try { flush(); } catch { /* keep the learner's own error */ }
      }
      // Anything but a Python exception means the runtime itself broke (for example, its stack
      // overflowed). It cannot be used again, so the runner starts a new one for the next run.
      const crashed = started && error?.name !== 'PythonError';
      if (recorder && !crashed) {
        // The program ended with an error, or was stopped because it ran for too many steps.
        const trace = recorder.stop(false);
        const tooLong = error.type === 'TooLong';
        postMessage({ trace, output, success: tooLong, error: tooLong ? undefined : String(error).slice(-4500) });
        return;
      }
      postMessage({ output, success: false, startup: !started, crashed, error: crashed
        ? 'Python crashed and has been restarted. This often happens when a function keeps calling itself. Check your code and run it again.'
        : String(error).slice(-4500) });
    } finally {
      if (pyplot) {
        pyplot.close('all');
        pyplot.destroy();
      }
      globals?.destroy();
    }
  };
}
