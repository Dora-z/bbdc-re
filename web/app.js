/* BBDC Re — 不背单词第三方网页客户端（vanilla SPA，无构建步骤） */
const ICON = {
  home: '<path d="M3 10.8 12 3l9 7.8V20a1 1 0 0 1-1 1h-5v-6.5H9V21H4a1 1 0 0 1-1-1z"/>',
  books: '<path d="M2.5 5A2.5 2.5 0 0 1 5 2.5h6V19H5a2.5 2.5 0 0 0-2.5 2.5z"/><path d="M21.5 5A2.5 2.5 0 0 0 19 2.5h-6V19h6a2.5 2.5 0 0 1 2.5 2.5z"/>',
  book: '<path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z"/><path d="M4 21h15"/><path d="M8 7h7"/><path d="M8 11h5"/>',
  search: '<circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 5 5"/>',
  heart: '<path d="M20.4 5.6a5.5 5.5 0 0 0-7.8 0L12 6.2l-.6-.6a5.5 5.5 0 0 0-7.8 7.8L12 21l8.4-7.6a5.5 5.5 0 0 0 0-7.8z"/>',
  user: '<circle cx="12" cy="8" r="4"/><path d="M4 21c.7-4 3.4-6 8-6s7.3 2 8 6"/>',
  settings: '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.9l.1.1a2 2 0 0 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.9-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 0 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.9.3l-.1.1a2 2 0 0 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.9 1.7 1.7 0 0 0-1.5-1H3a2 2 0 0 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.9l-.1-.1a2 2 0 0 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.9.3h.1a1.7 1.7 0 0 0 1-1.5V3a2 2 0 0 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.9-.3l.1-.1a2 2 0 0 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.9v.1a1.7 1.7 0 0 0 1.5 1H21a2 2 0 0 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/>',
  back: '<path d="m15 18-6-6 6-6"/>',
  chevron: '<path d="m9 18 6-6-6-6"/>',
  arrowRight: '<path d="M5 12h14"/><path d="m13 6 6 6-6 6"/>',
  volume: '<path d="M11 5 6 9H2v6h4l5 4z"/><path d="M15.5 8.5a5 5 0 0 1 0 7"/><path d="M18.5 5.5a9 9 0 0 1 0 13"/>',
  star: '<path d="m12 3 2.7 5.6 6.2.9-4.5 4.3 1.1 6.2L12 17.1 6.5 20l1.1-6.2L3.1 9.5l6.2-.9z"/>',
  check: '<path d="m5 12 4.5 4.5L19 6.5"/>',
  x: '<path d="m6 6 12 12M18 6 6 18"/>',
  sync: '<path d="M20 7v5h-5"/><path d="M4 17v-5h5"/><path d="M6.1 8.5A7 7 0 0 1 18.7 9"/><path d="M17.9 15.5A7 7 0 0 1 5.3 15"/>',
  refresh: '<path d="M20 11a8 8 0 0 0-14.9-3"/><path d="M4 4v4h4"/><path d="M4 13a8 8 0 0 0 14.9 3"/><path d="M20 20v-4h-4"/>',
  rotate: '<path d="M3 12a9 9 0 1 0 3-6.7"/><path d="M3 4v5h5"/>',
  cards: '<rect x="3" y="5" width="14" height="14" rx="2"/><path d="M7 3h12a2 2 0 0 1 2 2v12"/>',
  target: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/><circle cx="12" cy="12" r="1"/>',
  flame: '<path d="M12 3c1 4 5 5.5 5 10a5 5 0 0 1-10 0c0-2 1-3.5 2.3-4.5.1 1.7.9 2.7 1.9 3.1C11 8.9 10.7 5.6 12 3z"/>',
  info: '<circle cx="12" cy="12" r="9"/><path d="M12 11v5"/><path d="M12 8h.01"/>',
  download: '<path d="M12 3v12"/><path d="m7 10 5 5 5-5"/><path d="M4 20h16"/>',
  trash: '<path d="M4 7h16"/><path d="M9 7V4h6v3"/><path d="m7 7 1 14h8l1-14"/>',
  key: '<circle cx="8" cy="15" r="4"/><path d="m11 12 9-9"/><path d="M17 6h4v4"/>',
  sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
  moon: '<path d="M20 15.2A8.5 8.5 0 0 1 8.8 4 8.5 8.5 0 1 0 20 15.2z"/>',
  calendar: '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M16 3v4M8 3v4M3 10h18"/>',
  clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
  chart: '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
  sparkles: '<path d="m12 3 1.6 4.4L18 9l-4.4 1.6L12 15l-1.6-4.4L6 9l4.4-1.6z"/><path d="m19 15 .8 2.2L22 18l-2.2.8L19 21l-.8-2.2L16 18l2.2-.8z"/>',
  logout: '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><path d="m16 17 5-5-5-5"/><path d="M21 12H9"/>',
  plus: '<path d="M12 5v14M5 12h14"/>',
  folder: '<path d="M3 7a2 2 0 0 1 2-2h5l2 2h7a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
  play: '<path d="m9 6 9 6-9 6z"/>',
  filter: '<path d="M4 6h16M7 12h10M10 18h4"/>',
  phone: '<path d="M5 4h4l2 5-2.5 1.5a12 12 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>'
};
function icon(name, cls = '') {
  return `<svg class="${cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICON[name] || ICON.info}</svg>`;
}
function iconCtl(name, label, action, extra = '') {
  return `<button class="icon-btn ${extra}" type="button" data-action="${action}" aria-label="${esc(label)}" title="${esc(label)}">${icon(name)}</button>`;
}
function esc(v) {
  return String(v ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}
function fmtCount(n) { return Number(n || 0).toLocaleString('zh-CN'); }
function greeting() {
  const h = new Date().getHours();
  return h < 6 ? '夜深了' : h < 12 ? '早上好' : h < 18 ? '下午好' : '晚上好';
}
function readRecent() {
  try { return JSON.parse(localStorage.getItem('bbdc_recent_searches') || '[]').slice(0, 5); } catch (e) { return []; }
}
function saveRecent(list) {
  try { localStorage.setItem('bbdc_recent_searches', JSON.stringify(list.slice(0, 5))); } catch (e) {}
}
function readTheme() {
  try { return localStorage.getItem('bbdc_theme') || 'system'; } catch (e) { return 'system'; }
}

const appFrame = document.getElementById('appFrame');
const appEl = document.getElementById('view');
const navEl = document.getElementById('bottomNav');
const sideNavEl = document.getElementById('sideNav');
const sideFootEl = document.getElementById('sideFoot');
const toastEl = document.getElementById('toast');
const modalRoot = document.getElementById('modalRoot');

const TOP_VIEWS = ['home', 'books', 'search', 'favorites', 'profile', 'settings', 'assist'];
const SIDE_ITEMS = [
  ['home', '学习', 'home'], ['books', '词书', 'books'], ['search', '词典', 'search'],
  ['assist', '辅助', 'sparkles'], ['favorites', '收藏', 'heart'], ['profile', '我的', 'user'], ['settings', '设置', 'settings']
];
const BOTTOM_ITEMS = [
  ['home', '学习', 'home'], ['books', '词书', 'books'], ['search', '词典', 'search'],
  ['favorites', '收藏', 'heart'], ['profile', '我的', 'user']
];

const state = {
  app: null, catalog: null, view: 'login',
  tabIdx: 0, lvl2Idx: -1, bookQuery: '', selectedCode: null,
  dictQuery: '', dictResults: [], dictLoaded: false,
  recentSearches: readRecent(),
  favorites: null, favoritesLoaded: false, favoritesLoading: false,
  loading: false, modal: null, lastFocused: null,
  syncing: false, catalogLoading: false, savingPref: false,
  theme: readTheme(),
  assist: { tab: 'spell', index: 0, total: 0, word: null, loading: false, error: '', requested: false,
            input: '', checked: null, selected: null, hint: false, attempts: 0, correct: 0, speakLang: 'US' }
};
let learn = null;
let examplePosition = { key: "", index: 0 };
let toastTimer = null;
let searchTimer = null;

// ---------------------------------------------------------------- theme
function prefersDark() {
  return window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
}
function resolvedTheme() { return document.documentElement.dataset.theme === 'dark' ? 'dark' : 'light'; }
function applyTheme(theme) {
  const dark = theme === 'dark' || (theme === 'system' && prefersDark());
  document.documentElement.dataset.theme = dark ? 'dark' : 'light';
  state.theme = theme;
  const meta = document.querySelector('meta[name="theme-color"]');
  if (meta) meta.setAttribute('content', dark ? '#14100e' : '#f7f1ea');
}
function setTheme(theme) {
  if (!['system', 'light', 'dark'].includes(theme)) theme = 'system';
  try { localStorage.setItem('bbdc_theme', theme); } catch (e) {}
  applyTheme(theme);
  renderNav();
  if (state.view === 'settings') render();
  else if (state.view === 'home') updateThemeButtons();
}
function toggleTheme() { setTheme(resolvedTheme() === 'dark' ? 'light' : 'dark'); }
function updateThemeButtons() {
  document.querySelectorAll('.home-topline [data-action="toggleTheme"]').forEach(btn => { btn.innerHTML = icon(resolvedTheme() === 'dark' ? 'sun' : 'moon'); });
}
if (window.matchMedia) {
  const mq = window.matchMedia('(prefers-color-scheme: dark)');
  const onSystemTheme = () => { if (state.theme === 'system') { applyTheme('system'); if (state.app) { renderNav(); if (state.view === 'home') updateThemeButtons(); } } };
  if (mq.addEventListener) mq.addEventListener('change', onSystemTheme); else if (mq.addListener) mq.addListener(onSystemTheme);
}

// ---------------------------------------------------------------- shared helpers
function bookBook() { return (state.app && state.app.selected_book) || {}; }
function prefs() { return (state.app && state.app.preferences) || { daily_goal: 20, learn_group_size: 20, review_group_size: 10, review_date_strategy: 0, auto_speak: false, accent: 'US' }; }
function toast(msg) {
  toastEl.textContent = msg;
  toastEl.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toastEl.classList.remove('show'), 3500);
}
async function api(path, opts = {}) {
  const res = await fetch(path, { headers: { 'Content-Type': 'application/json' }, ...opts });
  let data = null;
  try { data = await res.json(); } catch (e) { data = null; }
  if (!res.ok) throw new Error((data && data.error) || `请求失败（${res.status}）`);
  return data;
}
let audioPlayer = null;
let audioRequestId = 0;
function stopAudio() {
  audioRequestId += 1;
  if (audioPlayer) {
    try { audioPlayer.pause(); audioPlayer.removeAttribute('src'); audioPlayer.load(); } catch (e) {}
    audioPlayer = null;
  }
  if ('speechSynthesis' in window) {
    try { window.speechSynthesis.cancel(); } catch (e) {}
  }
}
function speakFallback(text, lang = 'en-US') {
  if (!('speechSynthesis' in window) || !text) { toast('当前浏览器不支持语音朗读'); return; }
  const u = new SpeechSynthesisUtterance(text);
  u.lang = lang || 'en-US'; u.rate = 0.95; u.pitch = 1;
  try {
    const voices = window.speechSynthesis.getVoices ? window.speechSynthesis.getVoices() : [];
    const wanted = String(u.lang || '').toLowerCase();
    const exact = voices.find(v => String(v.lang || '').toLowerCase() === wanted);
    const prefix = voices.find(v => String(v.lang || '').toLowerCase().startsWith(wanted.slice(0, 2)));
    if (exact || prefix) u.voice = exact || prefix;
    window.speechSynthesis.speak(u);
  } catch (e) { toast('语音朗读不可用'); }
}
function speak(text, lang = 'en-US') {
  if (!text) return;
  stopAudio();
  speakFallback(text, lang);
}
function playServerAudio(url, fallbackText, lang = 'en-US') {
  if (!url) { speak(fallbackText, lang); return; }
  stopAudio();
  const token = audioRequestId;
  try {
    const a = new Audio(url);
    audioPlayer = a;
    let failed = false;
    const fallback = () => {
      if (failed || token !== audioRequestId) return;
      failed = true;
      audioPlayer = null;
      speakFallback(fallbackText, lang);
    };
    a.addEventListener('error', fallback, { once: true });
    const played = a.play();
    if (played && played.catch) played.catch(fallback);
  } catch (e) { speakFallback(fallbackText, lang); }
}
function speakWordId(id, text, accent = 'US') {
  const a = String(accent || 'US').toUpperCase() === 'UK' ? 'UK' : 'US';
  if (!id) { speak(text, a === 'UK' ? 'en-GB' : 'en-US'); return; }
  playServerAudio('/api/audio/word/' + encodeURIComponent(id) + '?accent=' + a, text, a === 'UK' ? 'en-GB' : 'en-US');
}
function speakExampleId(id, text, index = 0) {
  if (!id) { speak(text, 'en-US'); return; }
  playServerAudio('/api/audio/sentence/' + encodeURIComponent(id) + '?index=' + encodeURIComponent(index), text, 'en-US');
}
function showLoading(text = '加载中…') {
  appEl.innerHTML = `<div class="empty-state"><span class="loading-line"><span class="spinner" aria-hidden="true"></span>${esc(text)}</span></div>`;
}
function rememberSearch(q) {
  q = String(q || '').trim();
  if (q.length < 2) return;
  const list = [q, ...state.recentSearches.filter(x => x.toLowerCase() !== q.toLowerCase())].slice(0, 5);
  state.recentSearches = list; saveRecent(list);
  if (state.view === 'search') renderDictChips();
}

// ---------------------------------------------------------------- navigation & routing
function renderSideFoot() {
  if (!sideFootEl) return;
  const s = (state.app && state.app.session) || {};
  const dark = resolvedTheme() === 'dark';
  sideFootEl.innerHTML = `
    <button class="side-theme" type="button" data-action="toggleTheme" aria-label="${dark ? '切换到浅色模式' : '切换到深色模式'}">
      ${icon(dark ? 'sun' : 'moon')}<span>${dark ? '浅色模式' : '深色模式'}</span>
    </button>
    <button class="side-account" type="button" data-action="go" data-view="profile" aria-label="打开我的">
      <span class="side-avatar" aria-hidden="true">${esc((s.account_name || '游').slice(0, 1))}</span>
      <span class="grow"><strong>${esc(s.account_name || '游客')}</strong><small>${s.has_token ? '官方接口已连接' : '本地模式'}</small></span>
      ${icon('chevron')}
    </button>`;
}
function renderNav() {
  const showChrome = TOP_VIEWS.includes(state.view);
  if (!showChrome) {
    navEl.hidden = true; navEl.innerHTML = '';
    if (sideNavEl) sideNavEl.innerHTML = '';
    if (sideFootEl) sideFootEl.innerHTML = '';
    return;
  }
  const active = state.view === 'settings' ? 'profile' : state.view;
  navEl.hidden = false;
  navEl.innerHTML = BOTTOM_ITEMS.map(([v, label, ic]) =>
    `<button type="button" data-action="nav" data-view="${v}" ${active === v ? 'aria-current="page"' : ''}>${icon(ic)}<span>${label}</span></button>`
  ).join('');
  if (sideNavEl) {
    sideNavEl.innerHTML = `<div class="side-label">导航</div>` + SIDE_ITEMS.map(([v, label, ic]) =>
      `<button class="side-nav-item" type="button" data-action="nav" data-view="${v}" ${state.view === v ? 'aria-current="page"' : ''}>${icon(ic)}<span>${label}</span></button>`
    ).join('');
  }
  renderSideFoot();
}
function parseHash() {
  const h = (location.hash || '').replace(/^#\/?/, '').split('?')[0];
  if (h === 'learn') return 'learn';
  return TOP_VIEWS.includes(h) ? h : null;
}
function go(view, opts = {}) {
  if (!TOP_VIEWS.includes(view)) view = 'home';
  if (view === 'favorites') { state.favoritesLoaded = false; if (!state.favoritesLoading) state.favorites = null; }
  const target = '#/' + view;
  if (opts.push !== false && location.hash !== target) history.pushState({ view }, '', target);
  else if (location.hash !== target) history.replaceState({ view }, '', target);
  state.view = view;
  render();
}
function onLocationChange() {
  let view = parseHash() || 'home';
  if (view === 'learn' && !learn) { view = 'home'; if (location.hash !== '#/home') history.replaceState({ view: 'home' }, '', '#/home'); }
  if (view === state.view) return;
  if (view === 'favorites') { state.favoritesLoaded = false; state.favorites = null; }
  state.view = view;
  render();
}
window.addEventListener('popstate', onLocationChange);
window.addEventListener('hashchange', onLocationChange);
function setView(view) { state.view = view; render(); }
function render() {
  renderNav();
  appFrame.classList.toggle('login-mode', state.view === 'login');
  appFrame.classList.toggle('learn-mode', state.view === 'learn');
  appEl.className = 'view' + (TOP_VIEWS.includes(state.view) ? ' has-nav' : '') + (state.view === 'login' ? ' login-page' : '') + (state.view === 'learn' ? ' learn-view' : '');
  if (state.view === 'login') renderLogin();
  else if (state.view === 'books') renderBooks();
  else if (state.view === 'home') renderHome();
  else if (state.view === 'learn') renderLearn();
  else if (state.view === 'search') renderSearch();
  else if (state.view === 'assist') renderAssist();
  else if (state.view === 'favorites') renderFavorites();
  else if (state.view === 'profile') renderProfile();
  else if (state.view === 'settings') renderSettings();
  const titles = { home: '学习', books: '词书', search: '词典', favorites: '收藏', profile: '我的', settings: '设置', learn: '学习', login: '登录' };
  document.title = `${titles[state.view] || '客户端'} · BBDC Re`;
  window.scrollTo(0, 0);
}

// ---------------------------------------------------------------- login
function logoBig(cls = '') {
  return `<div class="logo-mark large ${cls}" aria-hidden="true"><span>不</span><span>背</span></div>`;
}
function renderLogin() {
  appEl.innerHTML = `
    <section class="login-view" aria-labelledby="loginTitle">
      <div class="login-story">
        ${logoBig()}
        <p class="login-kicker">BBDC Re · 第三方网页客户端</p>
        <h1 class="login-title" id="loginTitle">在真实语境里，<br>把单词留下来。</h1>
        <p class="login-lead">基于不背单词 5.11.8 的 V3 协议复刻。把词书、词卡、复习和查词放进一个可以安装在桌面和手机的网页客户端里。</p>
        <ul class="login-features">
          <li><span class="feature-icon">${icon('books')}</span><div><strong>官方词书目录</strong><span>1,040 本词书，同步当前学习计划</span></div></li>
          <li><span class="feature-icon">${icon('cards')}</span><div><strong>官方同款学习引擎</strong><span>四选一 · 三级掌握度 · 次日复习</span></div></li>
          <li><span class="feature-icon">${icon('sync')}</span><div><strong>学习进度同步</strong><span>签名、加密与官方 V3 接口互通</span></div></li>
          <li><span class="feature-icon">${icon('download')}</span><div><strong>可安装的网页应用</strong><span>支持 PWA，离线也能打开界面</span></div></li>
        </ul>
        <p class="login-story-foot">${icon('info')} 访客模式使用 APK 内置 guest 凭据；账号 token / secret 只保存在本机。</p>
      </div>
      <div class="login-panel card">
        <div class="login-mobile-brand">
          ${logoBig('small')}
          <div class="login-mobile-copy"><strong>BBDC Re</strong><span>不背单词第三方网页客户端</span></div>
        </div>
        <div class="login-panel-head">
          <span class="eyebrow">START HERE</span>
          <h2>开始学习</h2>
          <p>不需要注册账号，先用访客会话体验完整流程。</p>
        </div>
        <div class="login-actions">
          <button class="btn btn-primary btn-lg btn-block" type="button" data-action="openSmsLogin">${icon('phone')} 手机号验证码登录</button>
          <button class="btn btn-green btn-lg btn-block" type="button" data-action="enterGuest">以访客身份进入 ${icon('arrowRight')}</button>
          <button class="btn btn-ghost btn-lg btn-block" type="button" data-action="openImport">${icon('key')} 导入官方账号会话</button>
        </div>
        <div class="login-panel-points">
          <div>${icon('check')}<span>官方短信接口发送与校验验证码</span></div>
          <div>${icon('check')}<span>官方词书目录与学习计划</span></div>
          <div>${icon('check')}<span>Leitner 小组 · 三级复习 · 次日巩固</span></div>
        </div>
        <div class="login-panel-foot">
          <span class="pill orange">${icon('key')} 官方 V3 协议已接入</span>
          <button class="text-link" type="button" data-action="openAbout">协议与数据说明 ${icon('chevron')}</button>
        </div>
      </div>
    </section>`;
}
function enterGuest() {
  try { localStorage.setItem('bbdc_entered', '1'); } catch (e) {}
  go('home', { push: false });
}

let smsCooldownUntil = 0;
let smsTimer = null;
function normalizePhone(raw) {
  let p = String(raw || '').replace(/[\s-]+/g, '');
  if (p.startsWith('+86')) p = p.slice(3);
  else if (p.length === 13 && p.startsWith('86')) p = p.slice(2);
  return p;
}
function smsHint(text, kind = '') {
  const hint = document.getElementById('smsHint');
  if (hint) { hint.textContent = text; hint.className = 'field-hint sms-hint' + (kind ? ' ' + kind : ''); }
}
function startSmsCountdown() {
  clearInterval(smsTimer);
  const tick = () => {
    const btn = document.getElementById('smsSendBtn');
    if (!btn) { clearInterval(smsTimer); smsTimer = null; return; }
    const left = Math.ceil((smsCooldownUntil - Date.now()) / 1000);
    if (left > 0) { btn.disabled = true; btn.textContent = `${left}s 后重发`; }
    else { btn.disabled = false; btn.textContent = '重新获取'; clearInterval(smsTimer); smsTimer = null; }
  };
  tick();
  smsTimer = setInterval(tick, 500);
}
function openSmsLogin() {
  state._smsSending = false;
  openModal(`<div class="modal-head"><div><h2>手机号验证码登录</h2><p>调用不背单词官方短信登录接口。验证码由官方服务器发送并校验，登录成功后切换到你的账号会话。</p></div>${iconCtl('x', '关闭', 'closeModal')}</div>
    <form id="smsLoginForm" autocomplete="off" novalidate>
      <div class="form-field"><label for="smsPhone">手机号</label>
        <div class="phone-input"><span>+86</span><input id="smsPhone" name="phone" type="tel" inputmode="numeric" maxlength="16" placeholder="请输入 11 位手机号" aria-describedby="smsHint" required></div>
      </div>
      <div class="form-field"><label for="smsCode">短信验证码</label>
        <div class="code-input"><input id="smsCode" name="code" type="text" inputmode="numeric" maxlength="6" placeholder="6 位验证码" required><button class="btn btn-soft" type="button" data-action="sendSmsCode" id="smsSendBtn">获取验证码</button></div>
      </div>
      <p class="field-hint sms-hint" id="smsHint" role="status">验证码通过官方 <code>2/sms/send/by-login</code> 发送。若官方提示操作频繁，请稍后再试。</p>
      <button class="btn btn-primary btn-lg btn-block" type="submit" id="smsLoginBtn">登录</button>
    </form>
    <p class="login-panel-foot sms-foot">${icon('key')} 登录成功后，账号 token / secret 只保存在本机后端会话中。</p>`, '手机号验证码登录');
  const form = document.getElementById('smsLoginForm');
  if (form) form.addEventListener('submit', submitSmsLogin);
  if (smsCooldownUntil > Date.now()) startSmsCountdown();
  const phone = document.getElementById('smsPhone');
  if (phone) setTimeout(() => phone.focus(), 40);
}
async function sendSmsCode() {
  const btn = document.getElementById('smsSendBtn');
  const phone = normalizePhone(document.getElementById('smsPhone')?.value);
  if (!/^1\d{10}$/.test(phone)) { smsHint('请输入 11 位手机号', 'error'); document.getElementById('smsPhone')?.focus(); return; }
  if (state._smsSending || (btn && btn.disabled)) return;
  state._smsSending = true;
  if (btn) { btn.disabled = true; btn.textContent = '发送中…'; }
  smsHint('正在请求官方验证码接口…');
  try {
    const res = await api('/api/auth/sms/send', { method: 'POST', body: JSON.stringify({ phone_number: phone }) });
    if (!res.ok) {
      smsHint(res.error || '验证码发送失败', 'error');
      toast(res.error || '验证码发送失败');
      if (btn) btn.disabled = false;
      return;
    }
    smsHint(res.message || '验证码已发送，请查收短信', 'ok');
    toast('验证码请求已发送');
    smsCooldownUntil = Date.now() + 60000;
    startSmsCountdown();
    document.getElementById('smsCode')?.focus();
  } catch (e) {
    smsHint(e.message || '验证码发送失败', 'error');
    toast(e.message || '验证码发送失败');
    if (btn) { btn.disabled = false; btn.textContent = '获取验证码'; }
  } finally { state._smsSending = false; }
}
async function submitSmsLogin(ev) {
  ev.preventDefault();
  const btn = document.getElementById('smsLoginBtn');
  const phone = normalizePhone(document.getElementById('smsPhone')?.value);
  const code = String(document.getElementById('smsCode')?.value || '').trim();
  if (!/^1\d{10}$/.test(phone)) { smsHint('请输入 11 位手机号', 'error'); document.getElementById('smsPhone')?.focus(); return; }
  if (!/^\d{6}$/.test(code)) { smsHint('请输入 6 位短信验证码', 'error'); document.getElementById('smsCode')?.focus(); return; }
  if (state._smsLoggingIn) return;
  state._smsLoggingIn = true;
  if (btn) { btn.disabled = true; btn.textContent = '登录中…'; }
  smsHint('正在校验验证码并建立账号会话…');
  try {
    const res = await api('/api/auth/sms/login', { method: 'POST', body: JSON.stringify({ phone_number: phone, sms_code: code }) });
    if (!res.ok) {
      smsHint(res.error || '登录失败', 'error');
      toast(res.error || '登录失败');
      if (btn) { btn.disabled = false; btn.textContent = '登录'; }
      return;
    }
    state.app = res.state || state.app;
    state.favoritesLoaded = false; state.favorites = null;
    try { localStorage.setItem('bbdc_entered', '1'); } catch (e) {}
    closeModal();
    toast(res.message || '手机号登录成功');
    go('home', { push: false });
  } catch (e) {
    smsHint(e.message || '登录失败', 'error');
    toast(e.message || '登录失败');
    if (btn) { btn.disabled = false; btn.textContent = '登录'; }
  } finally { state._smsLoggingIn = false; }
}

// ---------------------------------------------------------------- books
function coverUrl(book) {
  const cover = book && book.cover;
  if (!cover) return '';
  return cover.startsWith('http') ? cover : `https://img.beingfine.cn${cover}`;
}
function coverHtml(b) {
  const ch = (b.name || '词').trim().slice(0, 1);
  const url = coverUrl(b);
  return `<div class="book-cover" aria-hidden="true"><span class="cover-fallback">${esc(ch)}</span>${url ? `<img loading="lazy" src="${esc(url)}" alt="" onerror="this.remove()">` : ''}</div>`;
}
function currentBookCard() {
  const book = bookBook(); const st = state.app?.stats || {};
  const total = st.total || state.app?.pack?.total || 0;
  return `<section class="library-current card">
    ${coverHtml(book)}
    <div class="grow">
      <span class="eyebrow">当前词书</span>
      <h3>${esc(book.name || '英语四级 你还在背单词吗（新版）')}</h3>
      <div class="meta"><span>${esc(book.code || 'HZBCET4')}</span><span>·</span><span>v${esc(book.version ?? '')}</span><span>·</span><span>${fmtCount(book.count)} 词</span></div>
      <div class="library-current-actions">
        <button class="btn btn-primary btn-sm" type="button" data-action="startLearn">${icon('book')} 继续学习</button>
        <button class="btn btn-ghost btn-sm" type="button" data-action="go" data-view="home">回到首页</button>
      </div>
    </div>
    <div class="library-current-stat"><strong>${fmtCount(st.learned || 0)}</strong><span>已学 / ${fmtCount(total)}</span></div>
  </section>`;
}
function chaptersCard() {
  const a = state.app || {};
  const chapters = a.chapters || [];
  if (!chapters.length) return '';
  const rows = chapters.map(c => `<button class="list-row" type="button" data-action="startChapter" data-chapter="${esc(c.chapter_id)}">
    <span class="row-icon">${icon('book')}</span>
    <span class="grow"><span class="row-title">${esc(c.name)}</span><span class="row-sub" style="display:block">${fmtCount(c.word_count)} 个词位 · 已学 ${fmtCount(c.learned || 0)} / ${fmtCount(c.unique_word_count || c.word_count)}</span></span>
    <span class="row-right">开始 ${icon('chevron')}</span>
  </button>`).join('');
  return `<section class="panel chapters-panel" aria-label="词书章节">
    <div class="panel-head"><div><span class="eyebrow">CHAPTERS</span><h3>官方章节 · ${chapters.length} 个</h3></div><span class="pill green">HZBCET4 完整词表</span></div>
    <div class="card list-card chapter-list">${rows}</div>
  </section>`;
}
function renderBooks() {
  appEl.innerHTML = `
    <div class="page-head">
      <div><span class="eyebrow">LIBRARY</span><h2 class="section-title">词书</h2><p class="page-sub">选择任意官方词书即可切换；HZBCET4 已内置，其他词书首次选择时下载并解密完整词表。</p></div>
      <button class="btn btn-ghost btn-sm" type="button" data-action="refreshCatalog" ${state.catalogLoading ? 'disabled' : ''}>${icon('refresh')} ${state.catalogLoading ? '刷新中…' : '刷新目录'}</button>
    </div>
    ${currentBookCard()}
    ${chaptersCard()}
    <div class="library-tools">
      <div class="search-box" role="search">
        ${icon('search')}
        <label class="sr-only" for="bookSearch">搜索词书</label>
        <input id="bookSearch" type="search" placeholder="输入词书名或代码" autocomplete="off" value="${esc(state.bookQuery)}">
        <button class="icon-btn search-clear" type="button" data-action="clearBookSearch" aria-label="清空搜索" ${state.bookQuery ? '' : 'hidden'}>${icon('x')}</button>
      </div>
      <div class="tabs-scroll" id="lvl1Tabs" role="tablist" aria-label="词书分类"></div>
      <div class="sub-chips" id="lvl2Chips" aria-label="词书子分类"></div>
    </div>
    <div class="catalog-note">官方词书目录来自 <code>3/bb/wordbooks/for-guest</code> 接口快照。当前词书：${esc(state.app?.selected_book?.name || '')} · ${esc(state.app?.selected_book?.code || '')}，${fmtCount(state.app?.pack?.total || 0)} 个词。HZBCET4 已内置完整 ZPK/例句；其他官方词书首次选择时从官方 CDN 下载 ZIP，使用本机 <code>sqlcipher</code> 解密并缓存。</div>
    <div class="book-list" id="bookList"></div>`;
  bindBookEvents();
  renderBookTabs();
  renderBookList();
}
function activeTab() { return (state.catalog?.tabs || [])[state.tabIdx] || (state.catalog?.tabs || [])[0]; }
function renderBookTabs() {
  const tabs = state.catalog?.tabs || [];
  const tabsEl = document.getElementById('lvl1Tabs'); const chipsEl = document.getElementById('lvl2Chips');
  if (!tabsEl || !chipsEl) return;
  tabsEl.innerHTML = tabs.map((t, i) =>
    `<button class="tab" type="button" role="tab" aria-selected="${i === state.tabIdx}" data-action="bookTab" data-idx="${i}">${esc(t.lvl1Tag?.name || '分类')}</button>`
  ).join('');
  const lvl2 = activeTab()?.lvl2Tags || [];
  chipsEl.innerHTML = `<button class="chip" type="button" aria-pressed="${state.lvl2Idx === -1}" data-action="bookChip" data-idx="-1">全部</button>` +
    lvl2.map((t, i) => `<button class="chip" type="button" aria-pressed="${i === state.lvl2Idx}" data-action="bookChip" data-idx="${i}">${esc(t.name)}</button>`).join('');
}
function booksForView() {
  const books = state.catalog?.books || [];
  const q = (state.bookQuery || '').trim().toLowerCase();
  if (q) return books.filter(b => (b.name || '').toLowerCase().includes(q) || (b.code || '').toLowerCase().includes(q) || (b.desc || '').toLowerCase().includes(q));
  const tab = activeTab(); if (!tab) return books;
  const lvl2 = tab.lvl2Tags || [];
  const codeList = state.lvl2Idx >= 0 && lvl2[state.lvl2Idx] ? (lvl2[state.lvl2Idx].codeList || []) : lvl2.flatMap(x => x.codeList || []);
  if (!codeList.length) return books;
  const order = new Map(codeList.map((c, i) => [c, i]));
  return books.filter(b => order.has(b.code)).sort((a, b) => order.get(a.code) - order.get(b.code));
}
function renderBookList() {
  const listEl = document.getElementById('bookList'); if (!listEl) return;
  const results = booksForView();
  const MAX = 80;
  if (!results.length) {
    listEl.innerHTML = `<div class="book-empty card"><p>没有找到匹配的词书，换个关键词试试。</p></div>`;
    return;
  }
  listEl.innerHTML = results.slice(0, MAX).map(b => {
    const selected = state.selectedCode === b.code;
    return `<button class="book-row ${selected ? 'is-current' : ''}" type="button" data-action="selectBook" data-code="${esc(b.code)}">
      ${coverHtml(b)}
      <span class="grow">
        <span class="book-row-title"><h3>${esc(b.name)}</h3>${selected ? '<span class="pill orange">当前</span>' : ''}</span>
        <span class="desc">${esc(b.desc || b.labels || '')}</span>
        <span class="meta"><span>${fmtCount(b.count)} 词</span><span>·</span><span>${esc(b.code)}</span><span>·</span><span>v${esc(b.version ?? '')}</span></span>
      </span>
      <span class="faint" aria-hidden="true">${icon('chevron')}</span>
    </button>`;
  }).join('') + (results.length > MAX ? `<div class="dict-empty small">还有 ${results.length - MAX} 本词书，使用搜索可快速定位。</div>` : '');
}
function bindBookEvents() {
  const input = document.getElementById('bookSearch');
  if (input) input.addEventListener('input', () => {
    state.bookQuery = input.value;
    const clear = document.querySelector('[data-action="clearBookSearch"]');
    if (clear) clear.hidden = !input.value;
    renderBookList();
  });
}
async function selectBook(code) {
  if (state.loading) return;
  state.loading = true;
  try {
    toast('正在准备词书内容…');
    const res = await api('/api/book/select', { method: 'POST', body: JSON.stringify({ code }) });
    if (res.state) state.app = res.state;
    if (res.ok === false) { toast(res.error || '该词书尚未内置完整词表'); return; }
    state.selectedCode = state.app.selected_book?.code || code;
    toast(res.online_synced ? '词书已同步到官方账号' : '本地词书已就绪，在线同步未完成');
    go('home');
  } catch (e) { toast(e.message || '切换失败'); }
  finally { state.loading = false; if (state.view === 'books') renderBookList(); }
}
async function refreshCatalog() {
  if (state.catalogLoading) return;
  state.catalogLoading = true;
  if (state.view === 'books') renderBooks(); else renderNav();
  try {
    const res = await api('/api/catalog/refresh', { method: 'POST', body: '{}' });
    if (res.ok && res.catalog) {
      state.catalog = res.catalog;
      if (state.app) state.app.catalog_online = true;
      toast(`已刷新 ${fmtCount(res.books || (res.catalog.books || []).length)} 本词书`);
    } else toast('刷新失败：' + (res.error || '接口未返回词书'));
  } catch (e) { toast('刷新失败：' + (e.message || '网络错误')); }
  finally {
    state.catalogLoading = false;
    if (state.view === 'books' || state.view === 'profile') render();
  }
}

// ---------------------------------------------------------------- home
function weekChartHtml(weekly) {
  const days = weekly || [];
  const max = Math.max(1, ...days.map(d => d.count || 0));
  const total = days.reduce((sum, d) => sum + (d.count || 0), 0);
  const summary = days.map(d => `${d.weekday} ${d.count} 次`).join('，');
  return `<div class="week-chart" role="img" aria-label="最近七天学习次数：${esc(summary)}">
    ${days.map(d => `<div class="week-col">
      <span class="week-count">${d.count || ''}</span>
      <div class="week-track"><span style="height:${Math.round((d.count || 0) / max * 100)}%"></span></div>
      <span class="week-day">${esc(d.weekday)}</span>
    </div>`).join('')}
  </div>`;
}
function syncSummary(a) {
  const s = (a && a.sync) || {};
  if (!s.last_sync_at) return '尚未同步。点击后先拉取官方进度，再上传本地改动与词书百分比。';
  const t = new Date(s.last_sync_at * 1000).toLocaleString();
  let text = `上次同步 ${t} · 上传 ${s.last_uploaded || 0} 条 · 合并远端 ${s.last_merged || 0} 条`;
  if (s.last_error) text += ` · 上次错误：${s.last_error}`;
  return text;
}
function renderHome() {
  const a = state.app; if (!a) return;
  const book = a.selected_book || {}; const stats = a.stats || {};
  const p = prefs();
  const total = stats.total || a.pack?.total || 0;
  const learned = stats.learned || 0;
  const pct = total ? Math.round(learned / total * 100) : 0;
  const due = stats.due || 0;
  const newLeft = Math.max(0, total - learned);
  const todayLearned = a.today_learned || 0;
  const todayPct = Math.min(100, Math.round(todayLearned / Math.max(1, p.daily_goal) * 100));
  const weekly = a.weekly || [];
  const weekTotal = weekly.reduce((sum, d) => sum + (d.count || 0), 0);
  const dark = resolvedTheme() === 'dark';
  appEl.innerHTML = `
    <div class="topline home-topline">
      <div class="row">
        <div class="logo-mark" aria-hidden="true"><span>不</span><span>背</span></div>
        <div><div class="eyebrow">BBDC RE · ${greeting()}</div><h2>今天也学一点</h2></div>
      </div>
      <div class="row top-actions">
        <button class="icon-btn" type="button" data-action="toggleTheme" aria-label="切换深浅色模式" title="切换主题">${icon(dark ? 'sun' : 'moon')}</button>
        <button class="icon-btn avatar-btn" type="button" data-action="go" data-view="profile" aria-label="打开我的">${icon('user')}</button>
      </div>
    </div>
    <div class="dashboard-grid">
      <section class="home-hero" aria-label="当前词书与学习入口">
        <div class="hero-top">
          <div class="hero-avatar" aria-hidden="true">${esc((a.session?.account_name || '游').slice(0, 1))}</div>
          <div><div class="hero-user">${esc(a.session?.account_name || '游客')} · 学习计划</div></div>
          <span class="hero-chip">${esc(book.code || 'CET4')}</span>
        </div>
        <div class="hero-book">
          <div class="eyebrow">CURRENT WORDBOOK</div>
          <h1>${esc(book.name || '英语四级 你还在背单词吗（新版）')}</h1>
          <div class="hero-progress">
            <div class="progress-bar" aria-label="词书学习进度"><span style="width:${pct}%"></span></div>
            <span class="pct">${pct}%</span>
          </div>
        </div>
        <div class="bands">
          <button class="band" type="button" data-action="startLearn" aria-label="开始学习，${newLeft} 个新词">
            <small>${icon('book')} Learn</small><strong>${fmtCount(newLeft)}</strong>
            <span class="band-link">开始学习 ${icon('chevron')}</span>
          </button>
          <button class="band review" type="button" data-action="startReview" aria-label="开始复习，${due} 个到期词">
            <small>${icon('sync')} Review</small><strong>${fmtCount(due)}</strong>
            <span class="band-link">复习巩固 ${icon('chevron')}</span>
          </button>
        </div>
      </section>

      <section class="panel today-panel" aria-label="今日计划">
        <div class="panel-head">
          <div><span class="eyebrow">TODAY</span><h3>今日学习</h3></div>
          <span class="streak-chip" title="连续学习天数">${icon('flame')} ${fmtCount(a.streak || 0)} 天</span>
        </div>
        <div class="today-main">
          <div class="today-ring" style="--p:${todayPct}" role="img" aria-label="今日已学 ${todayLearned} 个词，目标 ${p.daily_goal} 个">
            <div><strong>${todayLearned}</strong><span>/ ${p.daily_goal} 词</span></div>
          </div>
          <div class="today-copy">
            <p>${todayLearned >= p.daily_goal ? '今天的计划完成了，保持这个节奏。' : todayLearned > 0 ? '已经开了个好头，再学一点就完成今天的目标。' : '今天还没有开始，先学一组热身吧。'}</p>
            <button class="text-link" type="button" data-action="go" data-view="settings">调整每日目标 ${icon('chevron')}</button>
          </div>
        </div>
        <div class="today-facts">
          <span>${icon('cards')} 学习组 ${p.learn_group_size} 词 · 复习组 ${p.review_group_size} 词</span>
          <span>${icon('clock')} 待复习 ${fmtCount(due)} 词</span>
        </div>
      </section>

      <div class="quick-grid">
        <div class="stat"><strong>${fmtCount(learned)}</strong><span>已学单词</span></div>
        <div class="stat"><strong>${fmtCount(due)}</strong><span>待复习</span></div>
        <div class="stat"><strong>${fmtCount(stats.favorites || 0)}</strong><span>已收藏</span></div>
        <div class="stat"><strong>${fmtCount(stats.familiar || 0)}</strong><span>已标熟</span></div>
      </div>

      <section class="assist-banner card" aria-label="辅助学习入口">
        <div class="assist-banner-icon">${icon('sparkles')}</div>
        <div class="grow"><strong>辅助学习模式</strong><span>拼写 · 听音 · 拆词 · 词根词缀 · 近义词 · 词组搭配</span></div>
        <button class="btn btn-ghost btn-sm" type="button" data-action="go" data-view="assist">进入辅助学习 ${icon('chevron')}</button>
      </section>

      <section class="panel plan-panel" aria-label="学习计划">
        <div class="panel-head">
          <div><span class="eyebrow">PLAN</span><h3>学习计划</h3></div>
          <button class="icon-btn small" type="button" data-action="go" data-view="books" aria-label="更换词书">${icon('chevron')}</button>
        </div>
        <div class="plan-book">
          <strong>${esc(book.name || '')}</strong>
          <span>${esc(book.code || '')} · v${esc(book.version ?? '')} · 每日 ${p.daily_goal} 词</span>
        </div>
        <div class="plan-rows">
          <div><span>学习每组</span><b>${p.learn_group_size} 词</b></div>
          <div><span>复习每组</span><b>${p.review_group_size} 词</b></div>
          <div><span>复习日期</span><b>${p.review_date_strategy === 1 ? '仅错词次日' : '全部次日'}</b></div>
          <div><span>完整词书</span><b>${fmtCount(a.pack?.total || 0)} 词 · ${fmtCount(a.pack?.chapters || 0)} 章</b></div>
        </div>
        <button class="btn btn-ghost btn-block btn-sm" type="button" data-action="go" data-view="settings">${icon('settings')} 调整学习设置</button>
      </section>

      <section class="panel chart-panel" aria-label="最近七天学习情况">
        <div class="panel-head">
          <div><span class="eyebrow">ACTIVITY</span><h3>最近 7 天</h3></div>
          <span class="chart-total">共 ${fmtCount(weekTotal)} 次练习</span>
        </div>
        ${weekChartHtml(weekly)}
      </section>

      <section class="panel sync-panel" aria-label="官方接口状态">
        <div class="panel-head">
          <div><span class="eyebrow">CONNECTION</span><h3>官方接口</h3></div>
          <span class="pill ${a.session?.has_token ? 'green' : ''}">${a.session?.has_token ? '已连接' : '离线'}</span>
        </div>
        <div class="sync-row">
          <span class="sync-dot ${a.session?.has_token ? 'ok' : ''}" aria-hidden="true"></span>
          <div class="grow"><strong>${esc(a.session?.account_name || '游客')} · UID ${esc(a.session?.user_id || '9999')}</strong><div class="small muted">${a.session?.has_token ? '签名与解密已接入 V3 协议' : '本地学习模式'}</div></div>
        </div>
        <button class="btn btn-soft btn-block" type="button" data-action="sync" ${state.syncing ? 'disabled' : ''}>${icon('sync')} ${state.syncing ? '同步中…' : '同步学习进度'}</button>
        <p class="pack-note">${esc(syncSummary(a))} 词级进度走 <code>bb/user-stat/process</code>（先合并远端 diff，再上传本地脏记录），词书百分比走 <code>bb/wordbook/learning</code>。</p>
      </section>
    </div>`;
}

// ---------------------------------------------------------------- learning
// The server owns the session: Leitner level / reinsertion gaps come from the
// probed official LearnStrategy, while review uses the three official grades.
async function startSession(mode, chapterId = null) {
  if (state.loading) return;
  state.loading = true;
  showLoading(mode === 'review' ? '正在整理到期复习…' : '正在准备学习分组…');
  try {
    const payload = { mode };
    if (chapterId) payload.chapter_id = chapterId;
    const res = await api('/api/learning/start', { method: 'POST', body: JSON.stringify(payload) });
    state.app = res.state || state.app;
    learn = {
      mode: res.mode || mode, current: res.current || null, total: res.total || 0,
      done_count: res.done_count || 0, finished: !!res.finished, early: !!res.early,
      emptyReason: res.reason || null, answered: false, selected: null, revealed: false,
      chapter_id: res.chapter_id || chapterId || null, chapter_name: res.chapter_name || '',
      response: null, pendingNext: null, submitting: false, spokenFor: null
    };
    state.view = 'learn';
    if (location.hash !== '#/learn') history.pushState({ view: 'learn' }, '', '#/learn');
    render();
  } catch (e) { toast(e.message || '开始学习失败'); state.view = 'home'; render(); }
  finally { state.loading = false; }
}
function currentWord() { return learn ? learn.current : null; }
function choiceText(o) {
  if (o.word) return o.word;
  return `${o.pos || ''} ${o.meaning || ''}`.trim();
}
function choiceCopy(o) {
  if (o.word) {
    return `<span class="choice-copy"><span class="meaning">${esc(o.word)}</span>${o.phonetic ? `<span class="choice-pos">${esc(o.phonetic)}</span>` : ''}</span>`;
  }
  return `<span class="choice-copy">${o.pos ? `<span class="choice-pos">${esc(o.pos)}</span>` : ''}<span class="meaning">${esc(o.meaning || '')}</span></span>`;
}
function optionHtml(w, enabled) {
  const opts = w.options || [];
  if (enabled) {
    return opts.map((o, i) => `<button class="choice" type="button" data-action="choose" data-id="${esc(o.id)}" aria-label="选项 ${i + 1}：${esc(choiceText(o))}">
      <span class="num">${i + 1}</span>${choiceCopy(o)}
    </button>`).join('');
  }
  const resp = learn.response || {};
  return opts.map((o, i) => {
    const isCorrect = o.id === resp.correct_id;
    const isSelected = learn.selected === o.id;
    let cls = '';
    if (isCorrect) cls = 'correct';
    else if (isSelected && !learn.revealed) cls = 'wrong';
    else cls = 'dimmed';
    const mark = isCorrect ? icon('check') : (isSelected ? icon('x') : String(i + 1));
    return `<button class="choice ${cls}" type="button" disabled>
      <span class="num">${mark}</span>${choiceCopy(o)}
      ${isCorrect ? '<span class="pill green">正确答案</span>' : (isSelected ? '<span class="pill">你的选择</span>' : '')}
    </button>`;
  }).join('');
}
function exampleList(w) {
  if (!w) return [];
  if (Array.isArray(w.examples) && w.examples.length) {
    return w.examples.filter(e => e && e.text);
  }
  if (w.example) {
    return [{
      text: w.example, zh: w.example_zh || '', audio: w.example_audio || '',
      source: w.example_source || '', fid: w.example_fid || '',
    }];
  }
  return [];
}
function exampleIndexFor(w, examples) {
  const key = String(w.id || w.word || '');
  if (examplePosition.key !== key) examplePosition = { key, index: 0 };
  if (!examples.length) return 0;
  examplePosition.index = ((Number(examplePosition.index) || 0) % examples.length + examples.length) % examples.length;
  return examplePosition.index;
}
function exampleBlock(w) {
  const examples = exampleList(w);
  if (!examples.length) return '';
  const idx = exampleIndexFor(w, examples);
  const cur = examples[idx];
  const id = esc(w.id || '');
  const play = cur.audio ? `<button class="example-play" type="button" data-action="speakExample" data-id="${id}" data-index="${idx}" data-text="${esc(cur.text)}" aria-label="播放官方例句音频" title="播放官方例句">${icon('volume')}</button>` : '';
  const nav = examples.length > 1
    ? `<div class="example-nav" role="group" aria-label="切换例句"><button type="button" data-action="cycleExample" data-id="${id}" data-dir="-1" aria-label="上一句例句">‹</button><span aria-live="polite">${idx + 1} / ${examples.length}</span><button type="button" data-action="cycleExample" data-id="${id}" data-dir="1" aria-label="下一句例句">›</button></div>`
    : '';
  const source = cur.source ? `<div class="example-source">${esc(cur.source)}</div>` : '';
  const still = cur.image && /^ListenData\//.test(cur.image)
    ? `<img class="example-still" src="https://static.beingfine.cn/${encodeURI(cur.image)}" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.remove()">`
    : '';
  const more = examples.length > 1 ? `<button class="example-next" type="button" data-action="cycleExample" data-id="${id}" data-dir="1">换一句 ${icon('chevron')}</button>` : '';
  return `<div class="example-wrap" id="exampleBlock"><div class="example-head"><h3 class="example-title">例句${play}</h3>${nav}</div><div class="example">${still}<div class="en">${esc(cur.text)}</div>${cur.zh ? `<div class="zh">${esc(cur.zh)}</div>` : ''}${source}</div><div class="example-foot">${more}</div></div>`;
}
function wordForExample(id) {
  if (learn && learn.current && String(learn.current.id) === String(id)) return learn.current;
  if (state.detailWord && String(state.detailWord.id) === String(id)) return state.detailWord;
  return null;
}
function cycleExample(id, dir) {
  const w = wordForExample(id);
  const examples = exampleList(w);
  if (!w || examples.length < 2) return;
  const step = Number(dir) < 0 ? -1 : 1;
  examplePosition.index = (exampleIndexFor(w, examples) + step + examples.length) % examples.length;
  if (state.view === 'learn' && learn && learn.current && String(learn.current.id) === String(id)) {
    render();
  } else {
    const box = document.getElementById('exampleBlock');
    if (box) box.outerHTML = exampleBlock(w);
  }
  const cur = examples[examplePosition.index];
  if (cur && cur.audio) speakExampleId(id, cur.text, examplePosition.index);
}
function openWordDetailModal(w) {
  const trans = (w.translation_lines || []).map(l => {
    const m = l.match(/^([a-z]+\.)\s*(.*)$/i);
    return m ? `<div class="definition-row"><span class="pos">${esc(m[1])}</span><span>${esc(m[2])}</span></div>` : `<div class="definition-row"><span>${esc(l)}</span></div>`;
  }).join('');
  const defs = (w.definition_lines || []).map(l => `<div class="definition-row"><span>${esc(l)}</span></div>`).join('');
  openModal(`<div class="modal-head"><div><div class="word-big">${esc(w.word)}</div><div class="phonetic-row"><button class="speak-btn" type="button" data-action="speakText" data-id="${esc(w.id)}" data-text="${esc(w.word)}" aria-label="朗读 ${esc(w.word)}">${icon('volume')}</button><span>${esc(w.phonetic || '')}</span></div></div>${iconCtl('x', '关闭', 'closeModal')}</div>
      <div class="detail-sheet">
        <h3 class="detail-label">释义</h3>${trans || `<div class="definition-row"><span>${esc(w.short_meaning || '')}</span></div>`}
        ${defs ? `<h3 class="detail-label">英文释义</h3>${defs}` : ''}
        ${exampleBlock(w)}
        ${assistDetailsBlock(w)}
        <div class="sheet-actions"><button class="btn btn-ghost" type="button" data-action="favoriteFromModal" data-id="${esc(w.id)}">${w.favorite ? '取消收藏' : '收藏单词'}</button><button class="btn btn-primary" type="button" data-action="closeModal">完成</button></div>
      </div>`, '单词详情');
}
function renderDefinitionBody(w) {
  const trans = (w.translation_lines || []).filter(Boolean);
  const defs = (w.definition_lines || []).filter(Boolean);
  const transHtml = trans.map(line => {
    const m = line.match(/^([a-z]+\.)\s*(.*)$/i);
    return m ? `<div class="definition-row"><span class="pos">${esc(m[1])}</span><span>${esc(m[2])}</span></div>` : `<div class="definition-row"><span>${esc(line)}</span></div>`;
  }).join('');
  const defsHtml = defs.length ? defs.map(line => `<div class="definition-row"><span>${esc(line)}</span></div>`).join('') : '';
  const example = exampleBlock(w);
  return `<h3>释义</h3>${transHtml || `<div class="definition-row"><span>${esc(w.short_meaning || '')}</span></div>`}
    ${defsHtml ? `<h3>英文释义</h3>${defsHtml}` : ''}${example}${assistDetailsBlock(w)}`;
}
function renderWordDetail(resp, l) {
  const w = resp.word || {};
  let banner = '';
  if (l.mode === 'review') {
    if (resp.test_mode_before === 1 || resp.test_mode_before === 2) {
      banner = resp.correct
        ? `<span class="result-banner correct">${icon('check')} 测试答对</span>`
        : `<span class="result-banner wrong">${icon('x')} 测试答错</span>`;
    } else {
      const map = {
        know: ['correct', '认识', 'check'], dim: ['dim', '模糊', 'info'], unknown: ['wrong', '不认识', 'x']
      };
      const [cls, label, ic] = map[resp.rating] || ['wrong', '已作答', 'info'];
      banner = `<span class="result-banner ${cls}">${icon(ic)} ${esc(label)}</span>`;
    }
  } else if (resp.correct) {
    banner = `<span class="result-banner correct">${icon('check')} 回答正确</span>`;
  } else if (l.revealed) {
    banner = `<span class="result-banner wrong">${icon('info')} 已看答案</span>`;
  } else {
    banner = `<span class="result-banner wrong">${icon('x')} 答错了</span>`;
  }
  return `<section class="detail-panel" aria-label="单词详情"><div>${banner}</div>${renderDefinitionBody(w)}</section>`;
}
function renderLearn() {
  if (!learn) { go('home', { push: false }); return; }
  if (!learn.current && !learn.answered) {
    if (learn.emptyReason) renderLearnEmpty(); else renderLearnSummary();
    return;
  }
  const w = learn.current; if (!w) { if (learn.emptyReason) renderLearnEmpty(); else renderLearnSummary(); return; }
  const isReview = learn.mode === 'review';
  const answered = learn.answered;
  const resp = learn.response;
  const total = learn.total || 0; const done = learn.done_count || 0;
  const pct = total ? Math.round(done / total * 100) : 0;
  const prefsNow = prefs();
  let body = '';
  let footer = '';
  const reviewMode = isReview
    ? Number(answered && resp ? (resp.test_mode_before ?? 0) : (w.test_mode ?? 0))
    : 0;
  const isChoiceReview = isReview && !answered && (reviewMode === 1 || reviewMode === 2);
  const showEnglish = !(isReview && !answered && reviewMode === 2);
  if (isReview) {
    if (answered && resp) {
      let hint;
      if (resp.finished_word && resp.schedule) {
        hint = `已记入 SuperMemory：官方评级 ${resp.schedule.grade || ''}，下次 ${resp.schedule.duration} 天后复习。`;
      } else if (reviewMode === 1 || reviewMode === 2) {
        hint = resp.correct
          ? '这一步答对了，按官方测试状态进入下一阶段；这个词稍后会在本组再次出现。'
          : '这一步答错了，按官方测试状态进入下一阶段；这个词稍后会在本组再次出现。';
      } else if (resp.rating === 'dim') {
        hint = '记为「模糊」，进入官方下一测试阶段；这个词稍后会在本组再次出现。';
      } else {
        hint = '记为「不认识」，进入官方下一测试阶段；这个词稍后会在本组再次出现。';
      }
      body = `<p class="learn-hint">${hint}</p>
        ${renderWordDetail(resp, learn)}`;
      footer = `<button class="btn btn-primary btn-lg btn-block" type="button" data-action="nextWord">${learn.pendingNext ? '下一词' : '完成本组'} ${icon('chevron')}</button>`;
    } else if (isChoiceReview) {
      const prompt = reviewMode === 2
        ? `<div class="meaning-prompt"><span class="eyebrow">看中文，选单词</span><p>${esc(w.short_meaning || '')}</p></div>`
        : '';
      body = `<p class="learn-hint">SuperMemory 官方测试模式 ${reviewMode}：${reviewMode === 1 ? '看英文单词，选出正确释义' : '看中文释义，选出对应英文单词'}。</p>
        ${prompt}
        <div class="choice-list" role="group" aria-label="复习测试选项">${optionHtml(w, true)}</div>`;
      footer = `<p class="review-footnote">官方复习测试阶段${learn.early ? '（提前复习）' : ''} · 键盘 1–4 选择</p>`;
    } else {
      body = `<p class="learn-hint">瞬间想起词义，选「认识」；思考后想起词义，选「模糊」；完全想不起来，选「不认识」。选择后显示释义。</p>
        <div class="rating-grid" role="group" aria-label="掌握程度评级">
          <button class="rating-btn know" type="button" data-action="rate" data-rating="know"><strong>认识</strong><span>瞬间想起词义</span><kbd>1</kbd></button>
          <button class="rating-btn dim" type="button" data-action="rate" data-rating="dim"><strong>模糊</strong><span>思考后想起</span><kbd>2</kbd></button>
          <button class="rating-btn unknown" type="button" data-action="rate" data-rating="unknown"><strong>不认识</strong><span>完全想不起来</span><kbd>3</kbd></button>
        </div>`;
      footer = `<p class="review-footnote">官方 SuperMemory 三级评级${learn.early ? '（提前复习）' : ''} · 键盘 1 / 2 / 3</p>`;
    }
  } else {
    const optsEnabled = !answered;
    const forLast = !learn.pendingNext;
    let hint = '先回想词义再选择，想不起来可以看答案。';
    if (answered && resp) {
      if (resp.correct) {
        hint = resp.finished_word
          ? '回答正确，已到最高层：本词完成新词学习，明天进入复习。'
          : `回答正确，进入第 ${resp.level} 层；按官方间隔 ${resp.gap} 后还会再见到它。`;
      } else {
        hint = '这次没想起来，已回到第 0 层，稍后会按官方间隔再次出现。';
      }
    }
    body = `<p class="learn-hint">${hint}</p>
      <div class="choice-list" role="group" aria-label="词义选项">${optionHtml(w, optsEnabled)}</div>
      ${answered && resp ? renderWordDetail(resp, learn) : ''}`;
    footer = answered
      ? `<button class="btn btn-primary btn-lg btn-block" type="button" data-action="nextWord">${forLast ? '完成本组' : '下一词'} ${icon('chevron')}</button>`
      : `<button class="reveal-link" type="button" data-action="reveal">看答案</button>`;
  }
  appEl.innerHTML = `
    <header class="learn-top">
      ${iconCtl('back', '返回首页', 'exitLearn')}
      <span class="count" aria-label="已完成 ${done} 个，共 ${total} 个">${done} / ${total}</span>
      <span class="spacer"></span>
      ${iconCtl('star', w.favorite ? '取消收藏' : '收藏单词', 'toggleFavorite', w.favorite ? 'active' : '')}
      ${iconCtl('volume', '朗读单词', 'speakWord')}
      <button class="icon-btn" type="button" data-action="familiar" aria-label="标熟单词，移出当前组" title="标熟单词"><span class="familiar-text">熟</span></button>
    </header>
    <div class="learn-progress"><span style="width:${pct}%"></span></div>
    <div class="learn-body">
      <div class="word-head">
        ${showEnglish ? `<h1 class="word" tabindex="-1" id="wordHeading">${esc(w.word)}</h1>
        <div class="word-meta">
          ${w.phonetic ? `<button class="speak-btn" type="button" data-action="speakWord" aria-label="播放 ${esc(w.word)} 的发音">${icon('volume')}</button><span class="phonetic">${esc(w.phonetic)}</span>` : ''}
        </div>` : `<span class="pill">中 → 英 测试</span>`}
      </div>
      ${body}
      <div class="learn-footer">${footer}</div>
      <div class="learn-progress-note"><span>${isReview ? (learn.early ? '巩固复习（提前）' : '到期复习') : '新词学习' + (learn.chapter_name ? ' · ' + esc(learn.chapter_name) : '') + ' · Leitner 间隔 3 / 3 / 4'}</span><span>${isReview ? (isChoiceReview ? '官方测试模式 ' + reviewMode : (reviewMode === 0 ? '官方三级评级' : '官方测试阶段')) : '键盘 1–4 选择 · Enter 确认'}</span></div>
    </div>`;
  if (prefsNow.auto_speak && !answered && learn.spokenFor !== w.id) {
    learn.spokenFor = w.id;
    const wordId = w.id;
    setTimeout(() => { if (learn && currentWord() && currentWord().id === wordId && !learn.answered) speakWordId(w.id, w.word, prefs().accent || 'US'); }, 220);
  }
  const heading = document.getElementById('wordHeading');
  if (answered && heading) heading.focus({ preventScroll: true });
}
function renderLearnEmpty() {
  learn.finished = true;
  const isReview = learn.mode === 'review';
  appEl.innerHTML = `<div class="empty-state"><div class="empty-icon">${icon(isReview ? 'sync' : 'book')}</div>
    <h2>${isReview ? '当前没有到期复习' : '当前词包的新词已经学完'}</h2>
    <p>${isReview ? '按官方默认策略，新学和复习通过「全部次日复习」排期；没有到期词时可以先去学习新词。' : '这本词书里没有待学新词了，可以切换词书或继续复习。'}</p>
    <div class="summary-actions" style="margin-top:22px">
      ${isReview ? `<button class="btn btn-primary btn-block" type="button" data-action="startLearn">开始学习新词</button>` : `<button class="btn btn-primary btn-block" type="button" data-action="startReview">去复习</button>`}
      <button class="btn btn-ghost btn-block" type="button" data-action="exitLearn">返回首页</button>
    </div></div>`;
}
function renderLearnSummary() {
  const total = learn.total || 0; const done = learn.done_count || 0;
  const isReview = learn.mode === 'review';
  appEl.innerHTML = `<div class="summary">
    <div class="big-ring" aria-label="本组完成 ${done} / ${total}"><strong>${done}/${total}</strong></div>
    <h2>${isReview ? '复习组完成' : '本组学习完成'}</h2>
    <p>${isReview ? '按官方三级评级完成了这一组复习' : '按官方 Leitner 分组完成了这一组新词学习'}，完成 ${done} 个词。</p>
    <div class="card info-card" style="text-align:left;margin-top:20px">
      <div class="kv"><span>当前词书</span><strong>${esc(bookBook().name || '')}</strong></div>
      <div class="kv"><span>累计已学</span><span>${fmtCount(state.app?.stats?.learned || 0)} 词</span></div>
      <div class="kv"><span>待复习</span><span>${fmtCount(state.app?.stats?.due || 0)} 词</span></div>
    </div>
    <div class="summary-actions">
      <button class="btn btn-primary btn-lg btn-block" type="button" data-action="learnAgain">${isReview ? '再复习一组' : '再学一组'}</button>
      <button class="btn btn-ghost btn-lg btn-block" type="button" data-action="syncAfterLearn">${icon('sync')} 同步进度到官方</button>
      <button class="btn btn-ghost btn-lg btn-block" type="button" data-action="exitLearn">返回首页</button>
    </div>
  </div>`;
}
function speakCurrent() { const w = currentWord(); if (w) speakWordId(w.id, w.word, prefs().accent || 'US'); }
async function chooseOption(id) {
  if (!learn || learn.answered) return;
  if (learn.mode === 'review') {
    await submitAnswer({ mode: 'review', word_id: currentWord().id, selected_id: id });
    return;
  }
  await submitAnswer({ mode: 'learn', word_id: currentWord().id, selected_id: id, revealed: false });
}
async function revealAnswer() {
  if (!learn || learn.mode !== 'learn' || learn.answered) return;
  await submitAnswer({ mode: 'learn', word_id: currentWord().id, selected_id: null, revealed: true });
}
async function rateWord(rating) {
  if (!learn || learn.mode !== 'review' || learn.answered) return;
  await submitAnswer({ mode: 'review', word_id: currentWord().id, rating });
}
async function submitAnswer(payload) {
  if (!learn || learn.answered || learn.submitting) return;
  learn.submitting = true;
  try {
    const resp = await api('/api/answer', { method: 'POST', body: JSON.stringify(payload) });
    learn.answered = true;
    learn.selected = payload.selected_id ?? null;
    learn.revealed = !!payload.revealed;
    learn.response = resp;
    learn.pendingNext = resp.next || null;
    learn.done_count = resp.done_count ?? learn.done_count;
    learn.total = resp.total ?? learn.total;
    learn.finished = !!resp.finished;
    state.app = resp.state || state.app;
    render();
  } catch (e) { toast(e.message || '提交失败'); }
  finally { if (learn) learn.submitting = false; }
}
function nextWord() {
  if (!learn) return;
  const next = learn.pendingNext;
  learn.pendingNext = null; learn.answered = false; learn.selected = null; learn.revealed = false; learn.response = null;
  if (next) { learn.current = next; learn.finished = false; }
  else { learn.current = null; learn.finished = true; }
  render();
}
async function toggleFavorite() {
  const w = currentWord(); if (!w) return;
  try {
    const res = await api('/api/favorite', { method: 'POST', body: JSON.stringify({ word_id: w.id }) });
    w.favorite = res.favorite; state.app = res.state; state.favoritesLoaded = false; toast(res.favorite ? '已收藏' : '已取消收藏'); render();
  } catch (e) { toast(e.message); }
}
async function markFamiliar() {
  const w = currentWord(); if (!w || !learn) return;
  try {
    const res = await api('/api/familiar', { method: 'POST', body: JSON.stringify({ word_id: w.id, mode: learn.mode }) });
    state.app = res.state; toast(`已把 ${w.word} 标为熟悉`); state.favoritesLoaded = false;
    if (res.next !== undefined) {
      learn.current = res.next; learn.pendingNext = null; learn.answered = false; learn.selected = null;
      learn.revealed = false; learn.response = null; learn.finished = !!res.finished;
      learn.done_count = res.done_count ?? learn.done_count; learn.total = res.total ?? learn.total;
      render();
    } else { nextWord(); }
  } catch (e) { toast(e.message); }
}

// ---------------------------------------------------------------- dictionary
const POPULAR_WORDS = ['abandon', 'ability', 'academic', 'benefit', 'challenge'];
function dictChipsList() {
  const list = [...state.recentSearches, ...POPULAR_WORDS];
  const seen = new Set();
  return list.filter(q => { const k = q.toLowerCase(); if (seen.has(k)) return false; seen.add(k); return true; }).slice(0, 6);
}
function renderDictChips() {
  const el = document.getElementById('dictChips'); if (!el) return;
  el.innerHTML = `<span class="quick-label">${state.recentSearches.length ? '最近查词' : '试试这些'}</span>` +
    dictChipsList().map(q => `<button class="chip" type="button" data-action="dictChip" data-q="${esc(q)}">${esc(q)}</button>`).join('');
}
function renderSearch() {
  appEl.innerHTML = `
    <div class="page-head dict-head">
      <div><span class="eyebrow">DICTIONARY</span><h2 class="section-title">词典</h2><p class="page-sub">HZBCET4 完整官方词书（6,135 词），支持英文与中文释义查询。</p></div>
      <span class="pill">${fmtCount(state.app?.pack?.total || 0)} 词</span>
    </div>
    <div class="dict-tools">
      <div class="search-box" role="search">
        ${icon('search')}
        <label class="sr-only" for="dictSearch">查单词或中文释义</label>
        <input id="dictSearch" type="search" enterkeyhint="search" placeholder="输入单词或中文释义" autocomplete="off" value="${esc(state.dictQuery)}">
        <button class="icon-btn search-clear" type="button" data-action="clearDictSearch" aria-label="清空搜索" ${state.dictQuery ? '' : 'hidden'}>${icon('x')}</button>
      </div>
      <div class="quick-chips" id="dictChips" aria-label="快速查词"></div>
    </div>
    <div id="dictResults" class="dict-results"></div>`;
  const input = document.getElementById('dictSearch');
  input.addEventListener('input', () => {
    state.dictQuery = input.value;
    const clear = document.querySelector('[data-action="clearDictSearch"]');
    if (clear) clear.hidden = !input.value;
    clearTimeout(searchTimer);
    searchTimer = setTimeout(() => doDictSearch(state.dictQuery), 180);
  });
  input.addEventListener('keydown', ev => {
    if (ev.key === 'Enter') { ev.preventDefault(); clearTimeout(searchTimer); doDictSearch(input.value); rememberSearch(input.value); }
  });
  renderDictChips();
  renderDictResults();
  if (!state.dictLoaded) doDictSearch('');
}
async function doDictSearch(q) {
  try {
    const res = await api('/api/search?q=' + encodeURIComponent(q || ''));
    state.dictResults = res.results || []; state.dictLoaded = true;
    renderDictResults();
  } catch (e) { toast(e.message || '搜索失败'); }
}
function renderDictResults() {
  const el = document.getElementById('dictResults'); if (!el) return;
  if (!state.dictLoaded) { el.innerHTML = `<div class="skeleton-card card"><div class="skeleton skeleton-line" style="width:35%"></div><div class="skeleton skeleton-line" style="width:72%"></div><div class="skeleton skeleton-line" style="width:55%"></div></div>`; return; }
  const results = state.dictResults || [];
  const query = (state.dictQuery || '').trim();
  if (!results.length) {
    el.innerHTML = `<div class="dict-empty card"><div class="empty-icon">${icon('search')}</div><p>${query ? '没有查到这个词，试试其他拼写或中文释义。' : '输入关键词开始查词。'}</p>${query ? `<button class="btn btn-ghost btn-sm" type="button" data-action="clearDictSearch">清空搜索</button>` : ''}</div>`;
    return;
  }
  el.innerHTML = `<div class="dict-result-meta">${query ? `“${esc(query)}” · ${results.length} 个结果` : `词包前 ${results.length} 个词`}</div>
    <div class="dict-list card">${results.map(w => `<button class="dict-result" type="button" data-action="wordDetail" data-id="${esc(w.id)}">
      <span class="grow"><span class="dict-word">${esc(w.word)}</span>${w.phonetic ? `<div class="phonetic">${esc(w.phonetic)}</div>` : ''}<div class="meaning">${esc(w.short_meaning || (w.translation_lines || [])[0] || '')}</div></span>
      ${w.favorite ? `<span class="dict-fav" title="已收藏">${icon('star')}</span>` : ''}
      <span class="arrow" aria-hidden="true">${icon('chevron')}</span>
    </button>`).join('')}</div>`;
}

// ---------------------------------------------------------------- auxiliary learning
const ASSIST_TABS = [
  ['spell', '拼写'], ['listen', '听音'], ['split', '拆词'],
  ['roots', '词根'], ['synonyms', '近义'], ['phrases', '搭配'], ['forms', '词形']
];
function highlightB(v) {
  return esc(v || '').replace(/&lt;b&gt;/g, '<mark>').replace(/&lt;\/b&gt;/g, '</mark>');
}
function assistSpeakButtons(w) {
  return `<button class="btn btn-primary btn-sm" type="button" data-action="assistPlay" data-text="${esc(w.word)}" data-lang="en-US">${icon('volume')} 美音</button>
    <button class="btn btn-ghost btn-sm" type="button" data-action="assistPlay" data-text="${esc(w.word)}" data-lang="en-GB">${icon('volume')} 英音</button>`;
}
function assistExams(exams) {
  return (exams || []).map(e => `<span class="assist-exam">${esc(e)}</span>`).join('');
}
function assistRootParts(w) {
  const r = w.word_root || {};
  const parts = [];
  if (r.prefix) parts.push(['前缀', r.prefix]);
  if (r.root) parts.push(['词根', r.root]);
  if (r.suffix) parts.push(['后缀', r.suffix]);
  return parts;
}
function assistEmpty(msg) {
  return `<div class="assist-empty card"><div class="empty-icon">${icon('info')}</div><p>${esc(msg)}</p></div>`;
}
function renderAssistRoots(w) {
  const r = w.word_root || {};
  const parts = assistRootParts(w);
  if (!Object.keys(r).length && !parts.length) return assistEmpty('官方词根库暂未收录这个词的拆词记忆。');
  return `<section class="assist-section">
    ${r.highlight ? `<div class="assist-breakdown">${highlightB(r.highlight)}</div>` : ''}
    ${parts.length ? `<div class="assist-parts">${parts.map(([label, val]) => `<div class="assist-part"><span>${label}</span><strong>${esc(val)}</strong></div>`).join('')}</div>` : ''}
    ${r.memory ? `<p class="assist-memory"><span class="eyebrow">记忆法</span>${esc(r.memory)}</p>` : ''}
    ${r.example ? `<p class="assist-example">${esc(r.example).replace(/\n/g, '<br>')}</p>` : ''}
    ${(r.family || []).length ? `<h3>同族词 <small>${r.family.length}</small></h3>
      <div class="assist-family">${r.family.map(f => `<div><strong>${esc(f.word)}</strong><span>${esc(f.interpret || '')}</span></div>`).join('')}</div>` : ''}
  </section>`;
}
function renderAssistSynonyms(w) {
  const syn = w.synonyms || [];
  if (!syn.length) return assistEmpty('官方近义词库暂未收录这个词。');
  return syn.map(g => `<section class="assist-section">
    <div class="assist-syn-head"><span class="assist-pos">${esc(g.pos || '')}</span><strong>${esc(g.meaning || '')}</strong></div>
    <div class="assist-word-chips">${(g.words || []).map(x => `<span class="assist-chip">${esc(x)}</span>`).join('')}</div>
  </section>`).join('');
}
function renderAssistPhrases(phrases) {
  if (!phrases || !phrases.length) return assistEmpty('官方 ZPK 暂未提供这个词的词组搭配。');
  const groups = [['collocation', '词组搭配'], ['phrase', '固定短语']];
  const html = groups.map(([kind, label]) => {
    const items = phrases.filter(p => (p.kind || 'collocation') === kind);
    if (!items.length) return '';
    return `<section class="assist-section">
      <h3>${label} <small>${items.length}</small></h3>
      <div class="assist-phrase-list">${items.map(p => `<div class="assist-phrase">
        <div class="assist-phrase-head"><strong>${esc(p.en)}</strong>${(p.exams || []).length ? `<span class="assist-exams">${assistExams(p.exams)}</span>` : ''}</div>
        <span class="assist-phrase-cn">${esc(p.cn || '')}</span>
      </div>`).join('')}</div>
    </section>`;
  }).join('');
  return html || assistEmpty('官方 ZPK 暂未提供这个词的词组搭配。');
}
function renderAssistForms(w) {
  const out = [];
  if ((w.spell_variants || []).length) {
    out.push(`<section class="assist-section"><h3>拼写变体 <small>${w.spell_variants.length}</small></h3>
      <div class="assist-word-chips">${w.spell_variants.map(x => `<span class="assist-chip">${esc(x)}</span>`).join('')}</div></section>`);
  }
  if ((w.morph_forms || []).length) {
    out.push(`<section class="assist-section"><h3>词形变化 <small>${w.morph_forms.length}</small></h3>
      <div class="assist-morph-list">${w.morph_forms.map(m => `<div class="assist-morph">
        <div><strong>${highlightB(m.diff || m.morph || '')}</strong>${m.morph ? `<span class="assist-morph-word">${esc(m.morph)}</span>` : ''}</div>
        ${(m.pron_us || m.pron_uk) ? `<span class="assist-phonetic">${esc(m.pron_us || m.pron_uk)}</span>` : ''}
        ${m.parse ? `<p>${esc(m.parse)}</p>` : ''}
      </div>`).join('')}</div></section>`);
  }
  const conf = [];
  for (const c of (w.confusable_v2 || [])) {
    if (c && c.w) conf.push({ word: c.w, meaning: c.i || '', parse: '' });
  }
  for (const c of (w.confused || [])) {
    if (c && c.word && !conf.some(x => x.word.toLowerCase() === c.word.toLowerCase())) {
      conf.push({ word: c.word, meaning: '', parse: c.parse || '' });
    }
  }
  if (conf.length) {
    out.push(`<section class="assist-section"><h3>易混词 <small>${conf.length}</small></h3>
      <div class="assist-confuse-list">${conf.map(c => `<div class="assist-confuse"><strong>${esc(c.word)}</strong>${c.meaning ? `<span>${esc(c.meaning)}</span>` : ''}${c.parse ? `<p>${highlightB(c.parse)}</p>` : ''}</div>`).join('')}</div>
      </section>`);
  }
  return out.length ? out.join('') : assistEmpty('官方词库暂未收录这个词的词形或易混词信息。');
}
function assistDetailsBlock(w) {
  if (!w) return '';
  const blocks = [];
  if (w.division) blocks.push(`<div class="assist-detail-row"><span class="eyebrow">官方拆词</span><strong class="assist-division">${esc(w.division)}</strong></div>`);
  if (w.word_root) blocks.push(renderAssistRoots(w));
  if ((w.synonyms || []).length) blocks.push(renderAssistSynonyms(w));
  if ((w.phrases || []).length) blocks.push(renderAssistPhrases(w.phrases));
  if ((w.morph_forms || []).length || (w.confusable_v2 || []).length || (w.confused || []).length || (w.spell_variants || []).length) blocks.push(renderAssistForms(w));
  if (!blocks.length) return '';
  return `<details class="details-block assist-details"><summary>辅助学习 · 拆词 / 词根 / 近义 / 搭配 / 词形</summary><div class="assist-details-body">${blocks.join('')}</div></details>`;
}
async function loadAssistWord(index) {
  const a = state.assist;
  if (a.loading) return;
  a.loading = true; a.requested = true; a.error = ''; a.checked = null; a.selected = null; a.hint = false;
  try {
    const res = await api('/api/assist/word?index=' + encodeURIComponent(index));
    a.word = res; a.index = Number(res.index || 0); a.total = Number(res.total || 0);
    if (!a.total) a.total = state.app?.pack?.total || 0;
  } catch (e) {
    a.error = e.message || '加载辅助学习词条失败';
  } finally {
    a.loading = false;
    if (state.view === 'assist') renderAssist();
  }
}
function setAssistTab(tab) {
  const a = state.assist;
  if (!ASSIST_TABS.some(([k]) => k === tab)) return;
  a.tab = tab; a.checked = null; a.selected = null; a.hint = false; a.input = '';
  renderAssist();
}
function checkAssistSpell() {
  const a = state.assist; const w = a.word; if (!w) return;
  const inp = document.getElementById('assistSpellInput');
  const value = inp ? inp.value : (a.input || '');
  a.input = value;
  if (!value.trim()) { toast('先输入英文拼写'); return; }
  const norm = s => String(s || '').trim().toLowerCase().replace(/[’]/g, "'").replace(/\s+/g, ' ');
  const accepted = [w.word, ...(w.spell_variants || [])].map(norm);
  a.checked = accepted.includes(norm(value));
  a.attempts = (a.attempts || 0) + 1;
  if (a.checked) a.correct = (a.correct || 0) + 1;
  renderAssist();
}
function chooseAssistOption(id) {
  const a = state.assist; const w = a.word; if (!w || a.checked !== null) return;
  a.selected = id;
  a.checked = String(id) === String(w.id);
  a.attempts = (a.attempts || 0) + 1;
  if (a.checked) a.correct = (a.correct || 0) + 1;
  renderAssist();
}
function renderAssist() {
  const a = state.assist;
  if (!a.word && !a.loading && !a.error && !a.requested) {
    a.requested = true;
    setTimeout(() => loadAssistWord(a.index), 0);
  }
  const w = a.word;
  const tab = a.tab;
  const hideWord = tab === 'spell' || tab === 'listen';
  let body = '';
  if (!w) {
    body = a.loading
      ? `<div class="skeleton-card card"><div class="skeleton skeleton-line" style="width:28%"></div><div class="skeleton skeleton-line" style="width:72%"></div><div class="skeleton skeleton-line" style="width:55%"></div></div>`
      : `<div class="assist-empty card"><div class="empty-icon">${icon('info')}</div><p>${esc(a.error || '没有可用的辅助学习词条')}</p><button class="btn btn-ghost btn-sm" type="button" data-action="assistRetry">重试</button></div>`;
  } else if (tab === 'spell') {
    const result = a.checked === null ? '' : (a.checked
      ? `<div class="assist-result ok">${icon('check')} 拼写正确 <strong>${esc(w.word)}</strong></div>`
      : `<div class="assist-result bad">${icon('x')} 拼写不对，正确答案是 <strong>${esc(w.word)}</strong></div>`);
    const variants = (w.spell_variants || []).filter(v => v.toLowerCase() !== w.word.toLowerCase());
    body = `<section class="assist-card card">
      <p class="learn-hint">看中文释义，拼出英文单词。拼写以官方词条及官方拼写变体为准；不会时可点「提示」查看官方音节拆分。</p>
      <div class="assist-prompt"><span class="eyebrow">中文释义</span><p>${esc(w.short_meaning || '')}</p></div>
      <div class="assist-speak-row">${assistSpeakButtons(w)}</div>
      <div class="assist-input-row">
        <label class="sr-only" for="assistSpellInput">输入英文拼写</label>
        <input id="assistSpellInput" class="assist-input" type="text" value="${esc(a.input || '')}" placeholder="输入英文单词" autocomplete="off" autocapitalize="off" spellcheck="false" enterkeyhint="done">
        <button class="btn btn-primary" type="button" data-action="assistCheck">检查</button>
        <button class="btn btn-ghost btn-sm" type="button" data-action="assistHint" ${a.hint ? 'disabled' : ''}>提示</button>
      </div>
      ${a.hint ? `<p class="assist-note">官方拆词：<strong class="assist-division">${esc(w.division || w.word)}</strong>${variants.length ? ` · 官方变体：${variants.map(esc).join(' / ')}` : ''}</p>` : ''}
      ${result}
      ${a.checked !== null ? `<p class="assist-note">${esc(w.word)}${w.phonetic ? ` · ${esc(w.phonetic)}` : ''} · ${esc(w.short_meaning || '')}</p>` : ''}
    </section>`;
  } else if (tab === 'listen') {
    const options = w.options || [];
    const buttons = options.map((o, i) => {
      let cls = ''; let mark = String(i + 1);
      if (a.checked !== null) {
        if (String(o.id) === String(w.id)) { cls = 'correct'; mark = icon('check'); }
        else if (String(o.id) === String(a.selected)) { cls = 'wrong'; mark = icon('x'); }
        else cls = 'dimmed';
      }
      return `<button class="choice ${cls}" type="button" data-action="assistChoice" data-id="${esc(o.id)}" ${a.checked !== null ? 'disabled' : ''} aria-label="选项 ${i + 1}：${esc((o.pos || '') + ' ' + (o.meaning || ''))}">
        <span class="num">${mark}</span>${choiceCopy(o)}
      </button>`;
    }).join('');
    body = `<section class="assist-card card">
      <p class="learn-hint">听发音，从四个释义中选出正确的一项。</p>
      <div class="assist-listen-row">${assistSpeakButtons(w)}</div>
      <p class="assist-note">美式 /${esc(w.us_pron || '')}/ · 英式 /${esc(w.uk_pron || '')}/ · 浏览器朗读（无本地音频文件时）</p>
      <div class="choice-list" role="group" aria-label="听音选义">${buttons}</div>
      ${a.checked !== null ? `<div class="assist-result ${a.checked ? 'ok' : 'bad'}">${a.checked ? icon('check') + ' 听懂了' : icon('x') + ' 没选对'} · 正确答案 <strong>${esc(w.word)}</strong> — ${esc(w.short_meaning || '')}</div>` : ''}
    </section>`;
  } else if (tab === 'split') {
    const variants = w.spell_variants || [];
    const morph = w.morph_forms || [];
    body = `<section class="assist-card card">
      <span class="eyebrow">官方音节拆分</span>
      <h2 class="assist-division-big">${esc(w.division || w.word)}</h2>
      <p class="assist-note">${w.division_raw ? `官方 division 索引：${esc(w.division_raw)}` : '该词在官方词典中无拆分索引'}</p>
      <div class="assist-speak-row">${assistSpeakButtons(w)}</div>
      ${variants.length ? `<p class="assist-note">拼写变体：${variants.map(esc).join(' / ')}</p>` : ''}
      ${morph.length ? `<p class="assist-note">词形变化：${morph.map(m => esc(m.morph || '')).filter(Boolean).join(' / ')}</p>` : ''}
    </section>
    ${renderAssistRoots(w)}`;
  } else if (tab === 'roots') {
    body = renderAssistRoots(w);
  } else if (tab === 'synonyms') {
    body = renderAssistSynonyms(w);
  } else if (tab === 'phrases') {
    body = renderAssistPhrases(w.phrases);
  } else {
    body = renderAssistForms(w);
  }
  const header = w && !hideWord ? `<div class="assist-word-head card">
      <span class="eyebrow">CURRENT WORD</span>
      <h2 class="assist-word">${esc(w.word)}</h2>
      <div class="word-meta"><span class="phonetic">${esc(w.us_pron ? '/ ' + w.us_pron + ' /' : (w.phonetic || ''))}</span>${w.division ? `<span class="pill">${esc(w.division)}</span>` : ''}</div>
    </div>` : (w && hideWord ? `<div class="assist-word-head card">
      <span class="eyebrow">${tab === 'spell' ? '拼写模式' : '听音模式'}</span>
      <p class="assist-secret">${tab === 'spell' ? esc(w.short_meaning || '') : '播放录音后选出释义；英文单词会在作答后显示。'}</p>
    </div>` : '');
  const tabs = ASSIST_TABS.map(([k, label]) =>
    `<button class="assist-tab ${a.tab === k ? 'is-active' : ''}" type="button" role="tab" aria-selected="${a.tab === k}" data-action="assistTab" data-tab="${k}">${label}</button>`
  ).join('');
  appEl.innerHTML = `
    <div class="page-head assist-page-head">
      <div><span class="eyebrow">AUXILIARY LEARNING</span><h2 class="section-title">辅助学习</h2><p class="page-sub">拼写 · 听音 · 拆词 · 词根词缀 · 近义词 · 词组搭配 · 词形。词条与 ZPK 内容来自官方 5.11.8 词库。</p></div>
      <span class="pill">${(a.attempts || 0) ? `练习 ${a.correct || 0}/${a.attempts}` : '不计入进度'}</span>
    </div>
    <div class="assist-tabs card" role="tablist" aria-label="辅助学习模式">${tabs}</div>
    ${header}
    ${body}
    <div class="assist-footer card">
      <span>第 ${(a.index || 0) + 1} / ${fmtCount(a.total || 0)} 词</span>
      <div class="assist-footer-actions">
        <button class="btn btn-ghost btn-sm" type="button" data-action="assistPrev">上一词</button>
        <button class="btn btn-ghost btn-sm" type="button" data-action="assistRandom">随机</button>
        <button class="btn btn-primary btn-sm" type="button" data-action="assistNext">下一词 ${icon('chevron')}</button>
      </div>
    </div>`;
  const inp = document.getElementById('assistSpellInput');
  if (inp) {
    inp.addEventListener('input', () => { state.assist.input = inp.value; });
    inp.addEventListener('keydown', ev => {
      if (ev.key === 'Enter') { ev.preventDefault(); checkAssistSpell(); }
    });
  }
  renderNav();
}

// ---------------------------------------------------------------- favorites
async function loadFavorites() {
  if (state.favoritesLoading) return;
  state.favoritesLoading = true;
  try {
    const res = await api('/api/favorites');
    state.favorites = res.results || [];
    state.favoritesError = '';
  } catch (e) {
    state.favorites = []; state.favoritesError = e.message || '加载失败';
  } finally {
    state.favoritesLoading = false; state.favoritesLoaded = true;
    if (state.view === 'favorites') render();
  }
}
function renderFavorites() {
  const count = state.favorites ? state.favorites.length : (state.app?.stats?.favorites || 0);
  const body = !state.favoritesLoaded
    ? `<div class="skeleton-card card"><div class="skeleton skeleton-line" style="width:30%"></div><div class="skeleton skeleton-line" style="width:70%"></div><div class="skeleton skeleton-line" style="width:52%"></div><div class="skeleton skeleton-line" style="width:62%"></div></div>`
    : (state.favoritesError ? `<div class="dict-empty card"><div class="empty-icon">${icon('info')}</div><p>${esc(state.favoritesError)}</p><button class="btn btn-ghost btn-sm" type="button" data-action="reloadFavorites">重试</button></div>` : (state.favorites || []).length ? `<div class="fav-list">${(state.favorites || []).map(w => `<article class="fav-row card">
      <button class="fav-main" type="button" data-action="wordDetail" data-id="${esc(w.id)}">
        <span class="grow"><span class="fav-word">${esc(w.word)}</span>${w.phonetic ? `<span class="fav-phonetic">${esc(w.phonetic)}</span>` : ''}<span class="fav-meaning">${esc(w.short_meaning || '')}</span></span>
      </button>
      <button class="icon-btn fav-remove" type="button" data-action="unfavoriteWord" data-id="${esc(w.id)}" aria-label="取消收藏 ${esc(w.word)}" title="取消收藏">${icon('star')}</button>
    </article>`).join('')}</div>` : `<div class="empty-state"><div class="empty-icon">${icon('star')}</div><h2>还没有收藏的单词</h2><p>在词典或学习时点击星标，把容易忘记的词留在这里。</p><div class="summary-actions"><button class="btn btn-primary" type="button" data-action="go" data-view="search">去词典看看</button><button class="btn btn-ghost" type="button" data-action="startLearn">开始学习</button></div></div>`);
  appEl.innerHTML = `
    <div class="page-head">
      <div><span class="eyebrow">FAVORITES</span><h2 class="section-title">收藏</h2><p class="page-sub">把值得再看一眼的单词留在这里。</p></div>
      <span class="pill">${fmtCount(count)} 词</span>
    </div>
    ${body}`;
  if (!state.favoritesLoaded && !state.favoritesLoading) loadFavorites();
}
async function unfavoriteWord(id) {
  try {
    const res = await api('/api/favorite', { method: 'POST', body: JSON.stringify({ word_id: id }) });
    state.app = res.state;
    state.favorites = (state.favorites || []).filter(w => w.id !== id);
    toast('已取消收藏');
    render();
  } catch (e) { toast(e.message || '操作失败'); }
}

// ---------------------------------------------------------------- profile
function renderProfile() {
  const a = state.app; if (!a) return; const s = a.session || {}; const st = a.stats || {}; const p = prefs();
  appEl.innerHTML = `
    <div class="page-head">
      <div><span class="eyebrow">ACCOUNT</span><h2 class="section-title">我的</h2><p class="page-sub">账号、学习数据与本地设置。</p></div>
      <span class="pill ${s.has_token ? 'green' : ''}">${s.has_token ? '已连接官方接口' : '离线'}</span>
    </div>
    <div class="profile-card card">
      <div class="profile-avatar" aria-hidden="true">${esc((s.account_name || '游').slice(0, 1))}</div>
      <div class="grow profile-copy"><h2>${esc(s.account_name || '游客')}</h2><p>${esc(s.label || '')}${s.phone ? ` · ${esc(s.phone.replace(/^(\d{3})\d{4}(\d{4})$/, '$1****$2'))}` : ''}</p><div class="small muted">UID ${esc(s.user_id || '9999')} · ${esc(s.channel || 'Baidu')}</div></div>
      <button class="icon-btn" type="button" data-action="go" data-view="settings" aria-label="打开设置">${icon('settings')}</button>
    </div>
    <div class="quick-grid profile-stats">
      <div class="stat"><strong>${fmtCount(st.learned || 0)}</strong><span>已学</span></div>
      <div class="stat"><strong>${fmtCount(st.due || 0)}</strong><span>待复习</span></div>
      <div class="stat"><strong>${fmtCount(st.favorites || 0)}</strong><span>收藏</span></div>
      <div class="stat"><strong>${fmtCount(st.familiar || 0)}</strong><span>标熟</span></div>
    </div>
    <div class="profile-columns">
      <section class="profile-section"><h3>学习</h3>
        <div class="card list-card">
          <button class="list-row" type="button" data-action="go" data-view="settings"><span class="row-icon">${icon('settings')}</span><span class="grow"><span class="row-title">学习设置</span><span class="row-sub" style="display:block">每日 ${p.daily_goal} 词 · 学习组 ${p.learn_group_size} · 复习组 ${p.review_group_size} · 自动发音${p.auto_speak ? '开' : '关'} · ${(p.accent || 'US') === 'UK' ? '英音' : '美音'}</span></span><span class="row-right">${icon('chevron')}</span></button>
          <button class="list-row" type="button" data-action="go" data-view="favorites"><span class="row-icon">${icon('star')}</span><span class="grow"><span class="row-title">收藏夹</span><span class="row-sub" style="display:block">${fmtCount(st.favorites || 0)} 个收藏单词</span></span><span class="row-right">${icon('chevron')}</span></button>
          <button class="list-row" type="button" data-action="go" data-view="books"><span class="row-icon">${icon('book')}</span><span class="grow"><span class="row-title">更换词书</span><span class="row-sub" style="display:block">当前：${esc(bookBook().name || '')}</span></span><span class="row-right">${icon('chevron')}</span></button>
        </div>
      </section>
      <section class="profile-section"><h3>同步与账号</h3>
        <div class="card list-card">
          <button class="list-row" type="button" data-action="sync" ${state.syncing ? 'disabled' : ''}><span class="row-icon">${icon('sync')}</span><span class="grow"><span class="row-title">${state.syncing ? '正在同步…' : '同步学习进度'}</span><span class="row-sub" style="display:block">双向同步词级进度，并上报 bb/wordbook/learning</span></span><span class="row-right">${icon('chevron')}</span></button>
          <button class="list-row" type="button" data-action="refreshCatalog" ${state.catalogLoading ? 'disabled' : ''}><span class="row-icon">${icon('refresh')}</span><span class="grow"><span class="row-title">${state.catalogLoading ? '正在刷新…' : '刷新官方词书目录'}</span><span class="row-sub" style="display:block">调用 for-guest 接口更新 1,040 本词书</span></span><span class="row-right">${icon('chevron')}</span></button>
          <button class="list-row" type="button" data-action="openSmsLogin"><span class="row-icon">${icon('phone')}</span><span class="grow"><span class="row-title">手机号验证码登录</span><span class="row-sub" style="display:block">调用官方短信登录接口，获取你的账号会话</span></span><span class="row-right">${icon('chevron')}</span></button>
          <button class="list-row" type="button" data-action="openImport"><span class="row-icon">${icon('key')}</span><span class="grow"><span class="row-title">导入官方账号会话</span><span class="row-sub" style="display:block">使用自己的 token / secret 调用接口</span></span><span class="row-right">${icon('chevron')}</span></button>
        </div>
      </section>
      <section class="profile-section"><h3>数据与关于</h3>
        <div class="card list-card">
          <button class="list-row" type="button" data-action="openAbout"><span class="row-icon">${icon('info')}</span><span class="grow"><span class="row-title">协议与逆向说明</span><span class="row-sub" style="display:block">签名、加密、144 条接口目录与证据</span></span><span class="row-right">${icon('chevron')}</span></button>
        </div>
      </section>
      <section class="profile-section"><h3>重置</h3>
        <div class="card list-card">
          <button class="list-row" type="button" data-action="resetProgress"><span class="row-icon danger-text">${icon('trash')}</span><span class="grow"><span class="row-title danger-text">清空本地学习进度</span><span class="row-sub" style="display:block">重置 SRS、收藏和活动记录</span></span></button>
          <button class="list-row" type="button" data-action="resetSession"><span class="row-icon danger-text">${icon('rotate')}</span><span class="grow"><span class="row-title danger-text">恢复官方访客会话</span><span class="row-sub" style="display:block">清空 token/secret 并重新使用 guest 凭据</span></span></button>
        </div>
      </section>
    </div>
    <p class="pack-note">本地完整词书：${esc(a.pack?.name || '')}。${esc(a.pack?.source || '')}</p>`;
}

// ---------------------------------------------------------------- settings
function segButton(action, key, value, current, label) {
  return `<button class="seg-btn" type="button" data-action="${action}" data-key="${esc(key)}" data-value="${esc(value)}" aria-pressed="${String(current) === String(value)}">${esc(label)}</button>`;
}
function renderSettings() {
  const p = prefs(); const a = state.app || {};
  const dailyOptions = [10, 20, 30, 50].includes(p.daily_goal) ? [10, 20, 30, 50] : [...[10, 20, 30, 50], p.daily_goal].sort((x, y) => x - y);
  const learnOptions = [10, 15, 20, 40, 100];
  const reviewOptions = [5, 10, 15, 20];
  appEl.innerHTML = `
    <div class="page-head">
      <div><span class="eyebrow">PREFERENCES</span><h2 class="section-title">学习设置</h2><p class="page-sub">采用官方 5.11.8 LearnUtils 的可选组数与复习日期策略，修改后即时保存。</p></div>
      <button class="btn btn-ghost btn-sm" type="button" data-action="go" data-view="profile">${icon('back')} 返回我的</button>
    </div>
    <div class="settings-grid">
      <section class="settings-card card">
        <div class="settings-head"><div><h3>每日目标</h3><p>首页“今日学习”的完成目标，不会限制你多学。</p></div><span class="pref-value">${p.daily_goal} 词</span></div>
        <div class="segmented" role="group" aria-label="每日目标">${dailyOptions.map(v => segButton('setPref', 'daily_goal', v, p.daily_goal, `${v} 词`)).join('')}</div>
      </section>
      <section class="settings-card card">
        <div class="settings-head"><div><h3>新词学习组</h3><p>官方 <code>getAllLearnStrategy(false)</code>：10 / 15 / 20 / 40 / 100 词一组。</p></div><span class="pref-value">${p.learn_group_size} 词/组</span></div>
        <div class="segmented" role="group" aria-label="新词学习组">${learnOptions.map(v => segButton('setPref', 'learn_group_size', v, p.learn_group_size, `${v} 词`)).join('')}</div>
      </section>
      <section class="settings-card card">
        <div class="settings-head"><div><h3>复习组</h3><p>官方 <code>getAllLearnStrategy(true)</code>：5 / 10 / 15 / 20 词一组。</p></div><span class="pref-value">${p.review_group_size} 词/组</span></div>
        <div class="segmented" role="group" aria-label="复习组">${reviewOptions.map(v => segButton('setPref', 'review_group_size', v, p.review_group_size, `${v} 词`)).join('')}</div>
      </section>
      <section class="settings-card card">
        <div class="settings-head"><div><h3>复习日期策略</h3><p>官方 <code>getReviewDateStrategy()</code> 默认是 0，即所有新学词次日复习。</p></div><span class="pref-value">${p.review_date_strategy === 1 ? '错词次日' : '全部次日'}</span></div>
        <div class="segmented" role="group" aria-label="复习日期策略">
          ${segButton('setPref', 'review_date_strategy', 0, p.review_date_strategy, '全部次日')}
          ${segButton('setPref', 'review_date_strategy', 1, p.review_date_strategy, '仅错词次日')}
        </div>
        <p class="field-hint" style="margin:10px 0 0">全部次日：所有新学单词均在次日复习；仅错词次日：只把当次学习错过的词排在次日，减少复习压力。</p>
      </section>
      <section class="settings-card card">
        <div class="settings-head"><div><h3>发音口音</h3><p>单词优先播放官方音频，美音/英音对应官方两条音轨；例句播放官方原声。</p></div><span class="pref-value">${(p.accent || 'US') === 'UK' ? '英音' : '美音'}</span></div>
        <div class="segmented" role="group" aria-label="发音口音">${segButton('setPref', 'accent', 'US', p.accent || 'US', '美音 US')}${segButton('setPref', 'accent', 'UK', p.accent || 'US', '英音 UK')}</div>
      </section>
      <section class="settings-card card">
        <div class="toggle-row">
          <div><h3>自动发音</h3><p>进入每个新词或复习词时自动播放官方单词音频。</p></div>
          <button class="switch ${p.auto_speak ? 'on' : ''}" type="button" role="switch" aria-checked="${p.auto_speak}" aria-label="自动发音" data-action="toggleAutoSpeak"><span></span></button>
        </div>
      </section>
      <section class="settings-card card">
        <div class="settings-head"><div><h3>外观</h3><p>选择界面主题，也可以跟随系统。</p></div><span class="pref-value">${state.theme === 'system' ? '跟随系统' : state.theme === 'dark' ? '深色' : '浅色'}</span></div>
        <div class="segmented" role="group" aria-label="主题">${[['system', '跟随系统'], ['light', '浅色'], ['dark', '深色']].map(([v, label]) => `<button class="seg-btn" type="button" data-action="setTheme" data-theme="${v}" aria-pressed="${state.theme === v}">${label}</button>`).join('')}</div>
      </section>
      <section class="settings-card card settings-wide">
        <div class="settings-head"><div><h3>官方学习引擎参数</h3><p>以下值来自运行中官方 APK 的 LearnUtils / LearnStrategy 反射探测，不作为普通偏好修改。</p></div><span class="pill">JNI 探测</span></div>
        <div class="engine-facts">
          <div><span>新词组</span><b>${p.learn_group_size} 词</b></div>
          <div><span>复习组</span><b>${p.review_group_size} 词</b></div>
          <div><span>Leitner 层间隔</span><b>3 / 3 / 4</b></div>
          <div><span>maxLevel</span><b>3</b></div>
          <div><span>评级</span><b>认识 · 模糊 · 不认识</b></div>
          <div><span>默认复习模型</span><b>SuperMemory · EN→CH</b></div>
        </div>
      </section>
      <section class="settings-card card settings-wide">
        <div class="settings-head"><div><h3>数据与会话</h3><p>学习记录保存在本机；官方同步会使用当前账号会话。</p></div></div>
        <div class="list-card settings-list">
          <button class="list-row" type="button" data-action="openImport"><span class="row-icon">${icon('key')}</span><span class="grow"><span class="row-title">导入官方账号会话</span><span class="row-sub" style="display:block">替换当前 token / secret / user_id</span></span><span class="row-right">${icon('chevron')}</span></button>
          <button class="list-row" type="button" data-action="resetProgress"><span class="row-icon danger-text">${icon('trash')}</span><span class="grow"><span class="row-title danger-text">清空本地学习进度</span><span class="row-sub" style="display:block">删除本机的学习、收藏与活动记录</span></span></button>
          <button class="list-row" type="button" data-action="resetSession"><span class="row-icon danger-text">${icon('rotate')}</span><span class="grow"><span class="row-title danger-text">恢复官方访客会话</span><span class="row-sub" style="display:block">回到 APK 内置 guest 凭据</span></span></button>
        </div>
      </section>
      <section class="settings-card card settings-wide">
        <div class="settings-head"><div><h3>关于词包</h3><p>${esc(a.pack?.name || '')}</p></div><span class="pill">${fmtCount(a.pack?.total || 0)} 词</span></div>
        <p class="settings-note">${esc(a.pack?.source || '')}。词书按需从官方 CDN 下载并解密：HZBCET4 已内置 6,135 个词、41 章与全量 ZPK；其他超过 1,000 本官方词书可在词书页切换，首次选择会下载并缓存完整词表/官方章节（需要本机 sqlcipher），全局词典、近义、词根与全量 111,569 词官方 difficulty 已内置。单词和例句优先播放官方 CDN 音频，离线或 CDN 异常时回退浏览器语音合成。</p>
      </section>
    </div>`;
}
async function setPreference(key, value) {
  if (state.savingPref) return;
  state.savingPref = true;
  try {
    const res = await api('/api/settings', { method: 'POST', body: JSON.stringify({ [key]: value }) });
    state.app = res.state; toast('设置已保存');
    if (state.view === 'settings') render();
  } catch (e) { toast(e.message || '保存失败'); }
  finally { state.savingPref = false; }
}
async function toggleAutoSpeak() {
  await setPreference('auto_speak', !prefs().auto_speak);
}

// ---------------------------------------------------------------- modals
function openModal(html, label = '对话框') {
  state.lastFocused = document.activeElement;
  state.modal = label;
  modalRoot.innerHTML = `<div class="modal-scrim"><div class="modal-sheet" role="dialog" aria-modal="true" aria-label="${esc(label)}">${html}</div></div>`;
  const sheet = modalRoot.querySelector('.modal-sheet');
  if (sheet) {
    const f = sheet.querySelector('input, textarea, select') || sheet.querySelector('button');
    if (f) setTimeout(() => f.focus(), 40);
  }
}
function closeModal() {
  modalRoot.innerHTML = '';
  state.modal = null;
  if (state.lastFocused && state.lastFocused.focus) { try { state.lastFocused.focus(); } catch (e) {} }
}
function openImport() {
  openModal(`<div class="modal-head"><div><h2>导入官方账号会话</h2><p>用于真实账号请求；不填写时继续使用官方访客会话。</p></div>${iconCtl('x', '关闭', 'closeModal')}</div>
    <form id="importForm" autocomplete="off">
      <div class="form-field"><label for="impToken">token</label><input id="impToken" name="token" required spellcheck="false" autocomplete="off" placeholder="官方客户端会话中的 user_token"></div>
      <div class="form-field"><label for="impSecret">secret</label><input id="impSecret" name="secret" type="password" required spellcheck="false" autocomplete="new-password" placeholder="官方客户端会话中的 user_secret"></div>
      <div class="form-grid">
        <div class="form-field"><label for="impUser">user_id</label><input id="impUser" name="user_id" placeholder="例如 123456" inputmode="numeric" autocomplete="off"></div>
        <div class="form-field"><label for="impName">显示名称</label><input id="impName" name="account_name" placeholder="我的账号" autocomplete="off"></div>
      </div>
      <p class="field-hint">必须使用同一账号的 token、secret 与 user_id，否则线上接口会返回登录或权限错误。</p>
      <details class="details-block">
        <summary>设备参数（可选）</summary>
        <div class="form-field"><label for="impUdid">udid</label><input id="impUdid" name="udid" spellcheck="false" autocomplete="off"></div>
        <div class="form-field"><label for="impUmid">umid</label><input id="impUmid" name="umid" spellcheck="false" autocomplete="off"></div>
        <div class="form-field"><label for="impDevice">device</label><input id="impDevice" name="device" spellcheck="false" autocomplete="off"></div>
      </details>
      <div class="sheet-actions"><button class="btn btn-ghost" type="button" data-action="closeModal">取消</button><button class="btn btn-primary" type="submit">导入并连接</button></div>
    </form>`, '导入官方账号会话');
  const form = document.getElementById('importForm');
  form.addEventListener('submit', async ev => {
    ev.preventDefault();
    const fd = new FormData(form); const payload = {};
    fd.forEach((v, k) => { if (String(v).trim()) payload[k] = String(v).trim(); });
    try {
      const res = await api('/api/session/import', { method: 'POST', body: JSON.stringify(payload) });
      state.app = res.state; state.selectedCode = state.app.selected_book?.code || null; state.favoritesLoaded = false;
      closeModal(); toast('已导入账号会话'); go('home');
    } catch (e) { toast(e.message || '导入失败'); }
  });
}
function openAbout() {
  openModal(`<div class="modal-head"><div><h2>协议与逆向说明</h2><p>这个客户端复刻了核心接口的请求构造、签名与解密方式。</p></div>${iconCtl('x', '关闭', 'closeModal')}</div>
    <div class="stack about-stack">
      <div class="card info-card"><strong>请求签名</strong><div class="muted about-copy">参数（去掉 sign）按 key 排序，拼成 <code>k=v&amp;...</code>；AES-256-CBC/PKCS7 加密后 Base64，再取 MD5 小写。</div></div>
      <div class="card info-card"><strong>响应加密</strong><div class="muted about-copy">key = 会话 secret 的 32 字节 UTF-8；IV = <code>IscoolInitVector</code>；响应 <code>data_body</code> Base64 解码后 AES-CBC 解密。</div></div>
      <div class="card info-card"><strong>接口覆盖</strong><div class="muted about-copy">从 APK 字符串池恢复 144 条服务路径：20 条线上互通、2 条短信接口实测到官方业务校验（30002/30164）。学习引擎参数由官方 LearnUtils JNI 探针读取：学习组 20 词、复习组 10 词、Leitner 间隔 3/3/4、maxLevel 3。</div></div>
      <div class="card info-card"><strong>词包与数据</strong><div class="muted about-copy">官方词书目录超过 1,000 本：HZBCET4 已内置完整内容，其他词书首次选择时下载官方 ZIP、解密并缓存（需要本机 sqlcipher）。全局词典/近义/词根与 111,569 词官方 difficulty 已内置；HZBCET4 另含全量 ZPK 例句/搭配；单词与例句优先播放官方 CDN 音频，异常时回退浏览器语音合成。</div></div>
      <div class="card info-card"><strong>复现材料</strong><div class="muted about-copy">协议、接口目录、逆向记录与测试位于项目的 <code>docs/</code> 和 <code>tests/</code> 目录。</div></div>
    </div>
    <div class="sheet-actions"><button class="btn btn-primary btn-block" type="button" data-action="closeModal">知道了</button></div>`, '协议与逆向说明');
}
function confirmModal(title, body, confirmLabel, onConfirm) {
  state._confirm = onConfirm;
  openModal(`<div class="modal-head"><div><h2>${esc(title)}</h2><p>${esc(body)}</p></div>${iconCtl('x', '关闭', 'closeModal')}</div>
    <div class="sheet-actions"><button class="btn btn-ghost" type="button" data-action="closeModal">取消</button><button class="btn btn-primary" type="button" data-action="confirmAction">${esc(confirmLabel)}</button></div>`, title);
}
async function syncProgress() {
  if (state.syncing) return;
  state.syncing = true;
  document.querySelectorAll('[data-action="sync"]').forEach(b => { b.disabled = true; });
  toast('正在同步学习进度…');
  try {
    const res = await api('/api/sync', { method: 'POST', body: '{}' });
    if (res.ok) toast(res.message || '同步成功'); else toast('同步失败：' + (res.error || '接口错误'));
    if (res.state) state.app = res.state;
  } catch (e) { toast('同步失败：' + (e.message || '网络错误')); }
  finally {
    state.syncing = false;
    document.querySelectorAll('[data-action="sync"]').forEach(b => { b.disabled = false; });
  }
}
async function openWordDetail(id) {
  try {
    const w = await api('/api/word/' + encodeURIComponent(id));
    state.detailWord = w;
    openWordDetailModal(w);
  } catch (e) { toast(e.message || '加载失败'); }
}
async function favoriteFromModal(id) {
  try {
    const res = await api('/api/favorite', { method: 'POST', body: JSON.stringify({ word_id: id }) });
    state.app = res.state; state.favoritesLoaded = false; toast(res.favorite ? '已收藏' : '已取消收藏');
    closeModal();
    if (state.view === 'favorites') render();
  } catch (e) { toast(e.message); }
}

// ---------------------------------------------------------------- events
document.addEventListener('click', async ev => {
  const target = ev.target.closest('[data-action]');
  if (!target) return;
  const action = target.dataset.action;
  switch (action) {
    case 'enterGuest': enterGuest(); break;
    case 'openSmsLogin': openSmsLogin(); break;
    case 'sendSmsCode': sendSmsCode(); break;
    case 'rate': rateWord(target.dataset.rating); break;
    case 'nav': go(target.dataset.view); break;
    case 'go': go(target.dataset.view); break;
    case 'toggleTheme': toggleTheme(); break;
    case 'setTheme': setTheme(target.dataset.theme); break;
    case 'setPref': setPreference(target.dataset.key, target.dataset.value); break;
    case 'toggleAutoSpeak': toggleAutoSpeak(); break;
    case 'openImport': openImport(); break;
    case 'closeModal': closeModal(); break;
    case 'openAbout': openAbout(); break;
    case 'bookTab': state.tabIdx = Number(target.dataset.idx); state.lvl2Idx = -1; renderBookTabs(); renderBookList(); break;
    case 'bookChip': state.lvl2Idx = Number(target.dataset.idx); renderBookTabs(); renderBookList(); break;
    case 'clearBookSearch': {
      state.bookQuery = ''; const bi = document.getElementById('bookSearch');
      if (bi) { bi.value = ''; bi.focus(); } target.hidden = true; renderBookList(); break;
    }
    case 'selectBook': selectBook(target.dataset.code); break;
    case 'refreshCatalog': refreshCatalog(); break;
    case 'startLearn': startSession('learn'); break;
    case 'startChapter': startSession('learn', target.dataset.chapter); break;
    case 'startReview': startSession('review'); break;
    case 'exitLearn': learn = null; go('home'); break;
    case 'choose': chooseOption(target.dataset.id); break;
    case 'assistTab': setAssistTab(target.dataset.tab); break;
    case 'assistPrev': {
      const a = state.assist; const total = Math.max(1, a.total || 0);
      loadAssistWord((a.index - 1 + total) % total); break;
    }
    case 'assistNext': {
      const a = state.assist; const total = Math.max(1, a.total || 0);
      loadAssistWord((a.index + 1) % total); break;
    }
    case 'assistRandom': {
      const a = state.assist; const total = Math.max(1, a.total || 0);
      let next = a.index; if (total > 1) { do { next = Math.floor(Math.random() * total); } while (next === a.index); }
      loadAssistWord(next); break;
    }
    case 'assistRetry': state.assist.requested = false; state.assist.error = ''; state.assist.word = null; renderAssist(); break;
    case 'assistPlay': { state.assist.speakLang = target.dataset.lang === 'en-GB' ? 'UK' : 'US'; const aw = state.assist && state.assist.word; if (aw) speakWordId(aw.id, target.dataset.text || aw.word, state.assist.speakLang); else speak(target.dataset.text, target.dataset.lang || 'en-US'); break; }
    case 'assistHint': if (state.assist.word) { state.assist.hint = true; renderAssist(); } break;
    case 'assistCheck': checkAssistSpell(); break;
    case 'assistChoice': chooseAssistOption(target.dataset.id); break;
    case 'reveal': revealAnswer(); break;
    case 'nextWord': nextWord(); break;
    case 'speakWord': speakCurrent(); break;
    case 'toggleFavorite': toggleFavorite(); break;
    case 'familiar': markFamiliar(); break;
    case 'learnAgain': if (learn) startSession(learn.mode, learn.chapter_id); break;
    case 'syncAfterLearn': syncProgress(); break;
    case 'sync': syncProgress(); break;
    case 'wordDetail': {
      if (state.view === 'search') rememberSearch(state.dictQuery);
      openWordDetail(target.dataset.id); break;
    }
    case 'speakText': if (target.dataset.id) speakWordId(target.dataset.id, target.dataset.text, prefs().accent || 'US'); else speak(target.dataset.text); break;
    case 'speakExample': speakExampleId(target.dataset.id, target.dataset.text, Number(target.dataset.index || 0)); break;
    case 'cycleExample': cycleExample(target.dataset.id, Number(target.dataset.dir || 1)); break;
    case 'favoriteFromModal': favoriteFromModal(target.dataset.id); break;
    case 'dictChip': {
      const q = target.dataset.q || ''; state.dictQuery = q;
      const input = document.getElementById('dictSearch'); if (input) input.value = q;
      const clear = document.querySelector('.search-clear'); if (clear) clear.hidden = !q;
      doDictSearch(q); rememberSearch(q); break;
    }
    case 'clearDictSearch': {
      state.dictQuery = '';
      const input = document.getElementById('dictSearch'); if (input) { input.value = ''; input.focus(); }
      const clear = document.querySelector('.search-clear'); if (clear) clear.hidden = true;
      doDictSearch(''); break;
    }
    case 'unfavoriteWord': unfavoriteWord(target.dataset.id); break;
    case 'reloadFavorites': state.favoritesLoaded = false; state.favorites = null; state.favoritesError = ''; render(); break;
    case 'confirmAction': { const fn = state._confirm; state._confirm = null; closeModal(); if (fn) await fn(); break; }
    case 'resetProgress': confirmModal('清空本地学习进度？', '这会删除本机的学习记录、收藏和活动日志，不影响官方账号。', '清空', async () => {
      try {
        const res = await api('/api/progress/reset', { method: 'POST', body: '{}' });
        state.app = res.state; state.favoritesLoaded = false; state.favorites = null;
        toast('本地进度已清空'); render();
      } catch (e) { toast(e.message); }
    }); break;
    case 'resetSession': confirmModal('恢复官方访客会话？', '将清空导入的账号 token/secret，并使用 APK 内置的访客凭据。', '恢复访客', async () => {
      try {
        const res = await api('/api/session/reset', { method: 'POST', body: '{}' });
        state.app = res.state; state.favoritesLoaded = false; state.favorites = null;
        toast('已恢复官方访客会话'); render();
      } catch (e) { toast(e.message); }
    }); break;
    case 'reloadApp': location.reload(); break;
  }
});
modalRoot.addEventListener('click', ev => { if (ev.target.classList.contains('modal-scrim')) closeModal(); });

document.addEventListener('keydown', ev => {
  if (state.modal) {
    if (ev.key === 'Escape') { ev.preventDefault(); closeModal(); return; }
    if (ev.key === 'Tab') {
      const focusable = [...modalRoot.querySelectorAll('a[href], button:not([disabled]), input:not([disabled]), select, textarea, [tabindex]:not([tabindex="-1"])')].filter(el => el.offsetParent !== null);
      if (!focusable.length) return;
      const first = focusable[0]; const last = focusable[focusable.length - 1];
      if (ev.shiftKey && document.activeElement === first) { ev.preventDefault(); last.focus(); }
      else if (!ev.shiftKey && document.activeElement === last) { ev.preventDefault(); first.focus(); }
    }
    return;
  }
  if (state.view !== 'learn' || !learn || !learn.current) return;
  if (['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement?.tagName)) return;
  if (learn.answered) {
    if (ev.key === 'Enter') { ev.preventDefault(); nextWord(); }
    return;
  }
  if (learn.mode === 'review') {
    const tm = Number(currentWord()?.test_mode ?? 0);
    if ((tm === 1 || tm === 2) && ['1', '2', '3', '4'].includes(ev.key)) {
      const opt = currentWord()?.options?.[Number(ev.key) - 1];
      if (opt) { ev.preventDefault(); chooseOption(opt.id); return; }
    }
    if (tm === 0 && ['1', '2', '3'].includes(ev.key)) {
      ev.preventDefault(); rateWord({ '1': 'know', '2': 'dim', '3': 'unknown' }[ev.key]); return;
    }
  }
  if (learn.mode === 'learn' && ['1', '2', '3', '4'].includes(ev.key)) {
    const w = currentWord(); const opt = w?.options?.[Number(ev.key) - 1];
    if (opt) { ev.preventDefault(); chooseOption(opt.id); return; }
  }
  if (ev.key === 'Enter' && learn.mode === 'learn') { ev.preventDefault(); revealAnswer(); }
});

async function init() {
  applyTheme(state.theme);
  try {
    const [a, c] = await Promise.all([api('/api/state'), api('/api/catalog')]);
    state.app = a; state.catalog = c; state.selectedCode = a.selected_book?.code || null;
    let entered = false;
    try { entered = localStorage.getItem('bbdc_entered') === '1'; } catch (e) {}
    if (!entered) {
      state.view = 'login';
    } else {
      let v = parseHash();
      if (!v || (v === 'learn' && !learn)) v = 'home';
      state.view = v;
      const target = '#/' + v;
      if (location.hash !== target) history.replaceState({ view: v }, '', target);
    }
    render();
  } catch (e) {
    appEl.innerHTML = `<div class="empty-state"><div class="empty-icon">${icon('info')}</div><h2>连接本地服务失败</h2><p>${esc(e.message || '请确认后端已启动')}</p><button class="btn btn-primary" type="button" data-action="reloadApp">重试</button></div>`;
  }
  if ('serviceWorker' in navigator) {
    const registerSW = () => navigator.serviceWorker.register('/sw.js').catch(() => {});
    if (document.readyState === 'complete') registerSW();
    else window.addEventListener('load', registerSW);
  }
}
init();
