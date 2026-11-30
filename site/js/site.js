/* 网站自己的小功能（Claude 网页里由宿主提供的部分）：
 *   1. 浅色 / 深色主题切换（默认跟随系统），记在本机浏览器里
 *   2. 每个视图底部“数据来源”里列出这一视图用到的数据集和数据文件
 */
(function () {
  'use strict';
  const KEY = 'cs2-major-theme';
  const root = document.documentElement;
  const LABEL = {auto: '主题：跟随系统', light: '主题：浅色', dark: '主题：深色'};
  const NEXT = {auto: 'light', light: 'dark', dark: 'auto'};
  const get = () => { try { return localStorage.getItem(KEY) || 'auto'; } catch (e) { return 'auto'; } };
  const apply = (t) => {
    if (t === 'light' || t === 'dark') root.setAttribute('data-theme', t); else root.removeAttribute('data-theme');
  };
  let theme = get();
  apply(theme);

  const acts = document.querySelector('.sg-acts');
  if (acts) {
    const b = document.createElement('button');
    b.type = 'button';
    b.className = 'site-theme';
    b.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="8"/><path d="M12 4a8 8 0 0 0 0 16z" fill="currentColor"/></svg>';
    const lab = document.createElement('span');
    b.appendChild(lab);
    const show = () => { lab.textContent = LABEL[theme]; b.title = '切换浅色 / 深色主题（现在：' + LABEL[theme].slice(3) + '）'; };
    show();
    b.addEventListener('click', () => {
      theme = NEXT[theme] || 'auto';
      apply(theme);
      try { localStorage.setItem(KEY, theme); } catch (e) { /* storage unavailable */ }
      show();
    });
    acts.appendChild(b);
  }

  // datasets used in each view, listed in that view's 数据来源 box
  const SOURCES = (window.dash && window.dash.sources && window.dash.sources()) || {};
  document.querySelectorAll('.sg-view').forEach((view) => {
    const foot = view.querySelector('details.sg-foot');
    if (!foot) return;
    const used = new Set();
    view.querySelectorAll('[data-source]').forEach((el) => el.dataset.source.split(/\s+/).forEach((id) => { if (SOURCES[id]) used.add(id); }));
    if (!used.size) return;
    const h = document.createElement('p');
    h.className = 'site-dsh';
    h.textContent = '这一页用到的数据集（点文件名可以直接查看 JSON）：';
    const ul = document.createElement('ul');
    ul.className = 'site-ds';
    Array.from(used).sort().forEach((id) => {
      const s = SOURCES[id];
      const li = document.createElement('li');
      const b = document.createElement('b');
      b.textContent = s.title;
      const a = document.createElement('a');
      a.href = 'data/' + encodeURIComponent(s.file);
      a.textContent = s.file;
      a.target = '_blank';
      a.rel = 'noopener';
      li.append(b, ' · ', a);
      if (s.updated) li.append('（' + String(s.updated).slice(0, 10) + ' 更新）');
      if (s.description) { const p = document.createElement('span'); p.textContent = s.description; li.append(p); }
      ul.appendChild(li);
    });
    foot.append(h, ul);
  });
})();
