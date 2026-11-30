/* 赛事库的小型运行时：替代 Claude 网页（artifact）里的 dashboard 运行时，页面脚本不用改。
 *
 * 只实现页面用到的部分：
 *   dash.loader(id, {fn})        数据集怎么从数据文件里取出行
 *   dash.calc(id, {inputs, fn})  从数据集算出来的数字
 *   dash.data(id)                → {status, data, columns, message}
 *   dash.draw(name, fn)          注册绘制函数，对每个 [data-draw=name] 元素调用 fn(el)
 *   dash.draw(name)              重画这一类元素
 *   dash.onData(fn) / dash.setLink(id) / dash.refresh(id) / dash.params() 等
 *
 * 数据集清单和数据文件来自 data/data.js（tools/build_site.py 生成）：
 *   window.DASH_SOURCES = {id: {title, description, file, updated}}
 *   window.DASH_FILES   = {"singapore_2026.json": {...}, ...}
 * data.js 不在时改用 fetch('data/<file>')（需要用网页服务器打开）。
 */
(function () {
  'use strict';
  const SOURCES = window.DASH_SOURCES || {};
  const FILES = window.DASH_FILES || {};
  const loaders = {}, calcs = {}, draws = {}, listeners = [];
  const fetching = {}, failedFiles = {};
  let cache = {}, started = false, params = {};

  const result = (status, data, message) => ({
    status, data, message: message || null, refreshing: false, truncated: false, meta: null,
    columns: Array.isArray(data) && data.length && data[0] && typeof data[0] === 'object' ? Object.keys(data[0]) : []
  });
  const asRows = (answer) => {
    if (Array.isArray(answer)) return answer;
    if (answer && typeof answer === 'object') {
      for (const k of ['rows', 'data', 'results']) if (Array.isArray(answer[k])) return answer[k];
    }
    return answer;
  };

  function loadFile(file) {
    if (fetching[file] || failedFiles[file]) return;
    fetching[file] = fetch('data/' + file, {cache: 'no-cache'})
      .then((r) => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
      .then((json) => { FILES[file] = json; })
      .catch((e) => { failedFiles[file] = String(e && e.message || e); console.error('[dash] 读取 data/' + file + ' 失败：', e); })
      .then(() => { cache = {}; redrawAll(); });
  }

  function compute(id, stack) {
    if (cache[id]) return cache[id];
    let out;
    if (calcs[id]) {
      if (stack.indexOf(id) >= 0) return result('error', null, '循环引用：' + stack.concat(id).join(' → '));
      const ins = (calcs[id].inputs || []).map((i) => compute(i, stack.concat(id)));
      const bad = ins.find((d) => d.status !== 'ok');
      if (bad) {
        out = result(bad.status, null, bad.message);
      } else {
        try { out = result('ok', calcs[id].fn.apply(null, ins.map((d) => d.data))); }
        catch (e) { console.error('[dash] 计算 ' + id + ' 出错：', e); out = result('error', null, String(e && e.message || e)); }
      }
    } else if (SOURCES[id]) {
      const file = SOURCES[id].file;
      if (!(file in FILES)) {
        if (failedFiles[file]) return result('error', [], '数据文件 ' + file + ' 读取失败：' + failedFiles[file]);
        if (started) loadFile(file);
        return result('loading', []); // not cached: re-checked once the file arrives
      }
      try {
        const answer = FILES[file];
        out = result('ok', loaders[id] ? loaders[id].fn({answer, text: null, source: SOURCES[id]}) : asRows(answer));
      } catch (e) { console.error('[dash] 读取数据集 ' + id + ' 出错：', e); out = result('error', [], String(e && e.message || e)); }
    } else {
      return result('missing', calcs[id] ? null : [], '没有这个数据集：' + id);
    }
    cache[id] = out;
    return out;
  }

  function runDraw(name, el) {
    try { draws[name](el); }
    catch (e) { console.error('[dash] 绘制 ' + name + ' 出错：', e, el); }
  }
  function drawAll(name) {
    if (!draws[name]) return;
    document.querySelectorAll('[data-draw="' + name + '"]').forEach((el) => runDraw(name, el));
  }
  function redrawAll() {
    Object.keys(draws).forEach(drawAll);
    listeners.forEach((fn) => { try { fn(); } catch (e) { console.error('[dash] onData 出错：', e); } });
  }

  const dash = {
    loader(id, opts) { loaders[id] = opts || {}; cache = {}; },
    calc(id, opts) { calcs[id] = opts || {}; cache = {}; },
    data(id) { return compute(id, []); },
    draw(name, fn) {
      if (typeof fn === 'function') { draws[name] = fn; if (started) drawAll(name); return; }
      if (name === undefined) redrawAll(); else drawAll(name);
    },
    onData(fn) { listeners.push(fn); try { fn(); } catch (e) { console.error('[dash] onData 出错：', e); } },
    refresh(id) { cache = {}; redrawAll(); },
    params() { return Object.assign({}, params); },
    setParams(p) { params = Object.assign({}, params, p || {}); cache = {}; redrawAll(); },
    resetParams() { params = {}; cache = {}; redrawAll(); },
    setLink(id) {
      try { history.replaceState(null, '', id ? '#' + encodeURIComponent(id) : location.pathname + location.search); } catch (e) { /* file:// in some browsers */ }
    },
    sources() { return SOURCES; },
    colors: ['#f0a43a', '#2f6fb8', '#15824a', '#c53a3a', '#8a5cc2', '#3aa6a0', '#b0782a', '#5b6b7b'],
    start() {
      if (started) return;
      started = true;
      cache = {};
      redrawAll();
    }
  };
  window.dash = dash;
})();
