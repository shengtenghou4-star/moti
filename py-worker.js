let py = null;
self.onmessage = async (e) => {
  const m = e.data;
  if (m.type === 'init') {
    let err = '';
    for (const u of m.urls) {
      try { importScripts(u + 'pyodide.js'); py = await loadPyodide({ indexURL: u }); break; }
      catch (x) { err = String((x && x.message) || x); py = null; }
    }
    if (!py) { postMessage({ type: 'fail', err }); return; }
    try { py.runPython(m.harness); postMessage({ type: 'ready', v: py.version }); }
    catch (x) { postMessage({ type: 'fail', err: 'harness: ' + ((x && x.message) || x) }); }
    return;
  }
  if (m.type === 'call') {
    let out;
    try { py.globals.set('REQ', m.req); out = py.runPython('handle(REQ)'); }
    catch (x) { out = JSON.stringify({ ok: false, compile: { type: 'Internal', msg: String((x && x.message) || x).slice(-400), line: null, hint: '' }, tests: [] }); }
    postMessage({ type: 'res', id: m.id, out });
  }
};