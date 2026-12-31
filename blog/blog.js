/* BEGIN shared language preference (generated) */
/* Shared language preference. Bundled into each public controller by scripts/sync_language.py. */
(() => {
  'use strict';
  const key = 'light-year.language', cookie = 'ly_language';
  const valid = value => value === 'en' || value === 'zh-CN';
  const onPublicHost = () => {
    const host = globalThis.location?.hostname?.toLowerCase() || '';
    return globalThis.location?.protocol === 'https:' &&
      (host === 'light-year.space' || host.endsWith('.light-year.space'));
  };
  function deviceLanguage() {
    const primary = globalThis.navigator?.languages?.[0] || globalThis.navigator?.language || '';
    return /^zh(?:[-_]|$)/i.test(primary) ? 'zh-CN' : 'en';
  }
  function read() {
    // Domain preference exists only after deliberate language selection or entry into a legacy room.
    try {
      const stored = (document.cookie || '').split(';').map(part => part.trim())
        .find(part => part.startsWith(cookie + '='));
      const value = stored?.slice(cookie.length + 1);
      if (onPublicHost() && valid(value)) return value;
    } catch {}
    // Preserve previous per-origin preferences, and support disabled cookies.
    try {
      const value = localStorage.getItem(key);
      if (valid(value)) return value;
    } catch {}
    return deviceLanguage();
  }
  function remember(value) {
    if (!valid(value)) return;
    try {
      if (onPublicHost()) document.cookie =
        cookie + '=' + value + '; Domain=light-year.space; Path=/; Max-Age=31536000; SameSite=Lax; Secure';
    } catch {}
    try { localStorage.setItem(key, value); } catch {}
  }
  // A native edition must carry its language into older bilingual pages.
  // Visiting an edition URL alone never changes the stored preference.
  // Captured navigation also keeps legacy "back to room" links in that language.
  if (!globalThis.LightYearLanguage && globalThis.document?.addEventListener) {
    const rooms = new Set(['learn','career','universe','epoch','blog','explore','projects']);
    const hosts = new Set([...rooms,'journal','atlas','finance','market']);
    document.addEventListener('click', event => {
      const anchor = event.target?.closest?.('a[href]');
      if (!anchor || anchor.hasAttribute('download')) return;
      const raw = anchor.getAttribute('href');
      if (!raw || raw.startsWith('#')) return;
      const url = new URL(anchor.href, location.href);
      const publicHost = url.protocol === 'https:' && (url.hostname === 'light-year.space' || url.hostname.endsWith('.light-year.space'));
      if (url.origin !== location.origin && !publicHost) return;
      if (!['http:','https:'].includes(url.protocol)) return;
      const lang = /^zh/i.test(document.documentElement.lang) ? 'zh-CN' : 'en';
      const path = url.pathname;
      const room = path.match(/^\/([^/]+)\/$/)?.[1];
      const host = url.hostname.split('.')[0];
      const roomRoot = path === '/' || (room && rooms.has(room)) || path === '/about/';
      const nativeRoot = roomRoot || /^\/(?:zh\/|zh\/about\/|(?:learn|career|universe|epoch|blog|explore|projects)\/zh\/)$/.test(path);
      if (lang === 'zh-CN' && roomRoot) {
        // About lives under /zh/about/; independent rooms use /room/zh/.
        url.pathname = path === '/about/' ? '/zh/about/' : path + 'zh/';
        anchor.href = url.href;
      }
      const fromNative = document.body?.dataset?.gateway || document.body?.dataset?.edition;
      const routeRoom = path.match(/^\/([^/]+)\//)?.[1];
      if (fromNative && !nativeRoot && path.endsWith('/') &&
          (['learn','career','universe','epoch','blog','explore','orrery','harbor','postcards'].includes(routeRoom) ||
           (publicHost && hosts.has(host) && ['learn','career','universe','epoch','journal','explore'].includes(host)))) {
        remember(lang);
      }
    }, true);
  }
  globalThis.LightYearLanguage = Object.freeze({read, remember, deviceLanguage});
})();
/* END shared language preference (generated) */
(() => {
  'use strict';
  const key = 'light-year.language';
  const button = document.querySelector('#blog-language');
  const articleLocale = document.body.dataset.articleLocale;
  const alternate = document.body.dataset.altUrl;
  const editionLinks = Array.from(document.querySelectorAll('[data-zh-href][data-en-href]'));
  const labels = Array.from(document.querySelectorAll('[data-en]'), el => [el, el.dataset.zh ?? el.textContent, el.dataset.en]);
  const input = document.querySelector('#blog-search');
  const status = document.querySelector('#search-status');
  const topic = document.querySelector('#blog-topic');
  const order = document.querySelector('#blog-sort');
  const list = document.querySelector('.journal-list');
  const total = document.querySelector('#journal-total');
  const empty = document.querySelector('#blog-empty');
  const panel = document.querySelector('.filter-panel');
  const cards = Array.from(document.querySelectorAll('.journal-card[data-search]'));
  const magazine = list?.dataset.magazine === 'front';
  const front = magazine ? Array.from(list.children) : [];
  const chronological = magazine ? [...cards].sort((a,b)=>Number(a.dataset.rank)-Number(b.dataset.rank)) : [];
  let magazineMode = 'front';
  const ordinaryReader = document.body.classList.contains('journal-reader');
  const observationRoom = document.body.classList.contains('observation-room');
  const fushengRoom = document.body.classList.contains('fusheng-room');
  const menu = (magazine || ordinaryReader || observationRoom || fushengRoom) ? document.querySelector('#journal-menu') : null;
  if (menu) {
    const mast = menu.closest('.blog-header');
    const navigation = document.getElementById('journal-navigation');
    const close = () => { menu.setAttribute('aria-expanded','false'); mast.classList.remove('menu-open'); };
    menu.addEventListener('click', () => {
      const open = menu.getAttribute('aria-expanded') !== 'true';
      menu.setAttribute('aria-expanded', String(open));
      mast.classList.toggle('menu-open', open);
    });
    document.addEventListener('click', event => { if (!mast.contains(event.target)) close(); });
    document.addEventListener('focusin', event => { if (!mast.contains(event.target)) close(); });
    document.addEventListener('keydown', event => {
      if (event.key === 'Escape' && menu.getAttribute('aria-expanded') === 'true') { close(); menu.focus(); }
    });
    navigation.addEventListener('click', event => { if (event.target.closest('a[href]')) close(); });
    matchMedia('(max-width:900px)').addEventListener('change', close);
    document.body.classList.add('journal-menu-ready');
  }
  let english = false;
  let legacyDate = '';
  let renderedOrder = panel?.dataset.defaultOrder || 'latest';
  function filter(sync = false) {
    if (!input || !topic || !order || !list) return;
    if (magazine) {
      const mode = input.value.trim() || topic.value || legacyDate || order.value !== panel.dataset.defaultOrder
        ? order.value : 'front';
      if (mode !== magazineMode) {
        list.replaceChildren(...(mode === 'front' ? front : mode === 'oldest' ? [...chronological].reverse() : chronological));
        list.dataset.magazine = mode;
        magazineMode = mode;
      }
    } else if (renderedOrder !== order.value) {
      const sorted = order.value === panel.dataset.defaultOrder ? cards : [...cards].reverse();
      list.append(...sorted);
      renderedOrder = order.value;
    }
    const terms = input.value.trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);
    let count = 0;
    for (const card of cards) {
      card.hidden = !(terms.every(term => card.dataset.search.toLocaleLowerCase().includes(term))
        && (!topic.value || card.dataset.topics.split(" ").includes(topic.value))
        && (!legacyDate || card.dataset.date.startsWith(legacyDate)));
      if (!card.hidden) count++;
    }
    status.textContent = (legacyDate ? legacyDate + ' · ' : '') + (english ? count + (count === 1 ? ' article' : ' articles') : '共 ' + count + ' 篇文章');
    if(total) total.textContent = String(count).padStart(2,'0');
    if(empty) empty.hidden = count !== 0;
    if(sync) {
      const url = new URL((document.body.dataset.gateway ? location.pathname.replace(/\/index\.html$/,'/') : panel.dataset.route) || (location.hostname === 'journal.light-year.space' ? '/' : '/blog/'),location.origin);
      if(topic.value) url.searchParams.set('topic',topic.value);
      if(legacyDate) url.searchParams.set('date',legacyDate);
      if(order.value !== panel.dataset.defaultOrder) url.searchParams.set('sort',order.value);
      if(input.value.trim()) url.searchParams.set('q',input.value.trim());
      try {history.replaceState(null,'',url.pathname+url.search+location.hash);} catch {}
    }
  }
  function readFilters(){
    if(!panel) return;
    const params = new URLSearchParams(location.search);
    const legacy = location.pathname !== '/blog/' && location.pathname !== '/blog/index.html';
    const tag = params.get('topic') ?? (legacy ? panel.dataset.defaultTopic : '');
    const period = params.get('date') ?? (legacy ? panel.dataset.defaultDate : '');
    topic.value = Array.from(topic.options).some(o=>o.value===tag)?tag:'';
    legacyDate = /^\d{4}(?:-\d{2})?$/.test(period || '') ? period : '';
    const sort = params.get('sort');
    order.value = ['latest','oldest'].includes(sort) ? sort : panel.dataset.defaultOrder;
    input.value = params.get('q') || '';
    filter();
  }
  function setLanguage(en) {
    english = en;
    document.documentElement.lang = en ? 'en' : (document.body.dataset.edition ? 'zh-Hans' : 'zh-CN');
    for (const [el,zh,other] of labels) {el.textContent = en ? other : zh; if(el.hasAttribute('data-translation-title')) el.lang=en?'en':'zh-CN';}
    for (const link of editionLinks) link.setAttribute('href',en?link.dataset.enHref:link.dataset.zhHref);
    if(button) {
      button.textContent = en ? '中' : 'EN';
      button.setAttribute('aria-label', en ? '切换为中文' : 'Switch to English');
    }
    if (menu) menu.setAttribute('aria-label', en ? 'Navigation menu' : '导航菜单');
    if (input) input.placeholder = en ? input.dataset.placeholderEn : '标题、正文、日期…';
    filter();
    document.dispatchEvent(new Event('lylanguage'));
  }
  function readLanguage() {
    if (document.body.dataset.edition) return document.documentElement.lang === 'en';
    if (articleLocale) return articleLocale === 'en';
    return LightYearLanguage.read() === 'en';
  }
  button?.addEventListener('click', () => {
    if (alternate) {LightYearLanguage.remember(english?'zh-CN':'en'); location.href=alternate+(document.body.dataset.edition ? location.search : '')+location.hash;return;}
    setLanguage(!english);
    LightYearLanguage.remember(document.documentElement.lang);
  });
  input?.addEventListener('input', () => filter(true));
  topic?.addEventListener('change', () => filter(true));
  order?.addEventListener('change', () => filter(true));
  document.querySelector('#blog-reset')?.addEventListener('click', () => {
    input.value='';topic.value='';legacyDate='';order.value=panel.dataset.defaultOrder;filter(true);
  });
  window.addEventListener('popstate',readFilters);
  window.addEventListener('pageshow', () => {readFilters();setLanguage(readLanguage());});
  window.addEventListener('storage', event => { if (event.key === key) setLanguage(readLanguage()); });
  // Reading controls remain entirely on this device. No analytics, accounts
  // or server-side reading history are involved.
  const article = document.querySelector('.article-body');
  const sidebar = document.querySelector('.reading-sidebar');
  if (article && sidebar) {
    sidebar.hidden = false;
    const outline = document.querySelector('.reading-outline');
    const list = document.querySelector('#article-outline');
    const percent = document.querySelector('#reading-percent');
    const progress = document.querySelector('#article-progress');
    const headings = Array.from(article.querySelectorAll('h2,h3'));
    const links = headings.map((heading,index) => {
      if (!heading.id) {
        let id = 'read-section-' + (index+1);
        while (document.getElementById(id)) id += '-section';
        heading.id = id;
      }
      const item = document.createElement('li');
      if (heading.tagName === 'H3') item.classList.add('sub');
      const link = document.createElement('a');
      link.href = '#' + encodeURIComponent(heading.id);
      link.textContent = heading.textContent.trim();
      item.append(link);
      list.append(item);
      return link;
    });
    // A short ordinary note should not turn into a miniature dashboard.
    // Keep existing generated heading IDs for direct links even when its
    // navigation outline is not needed. Series retain their own behavior.
    const usefulOutline = !ordinaryReader || (headings.length >= 3 && Number(article.closest('.journal-article')?.dataset.readingMinutes || 0) >= 3);
    if (links.length && usefulOutline) {
      outline.hidden = false;
      outline.open = !window.matchMedia('(max-width: 880px)').matches;
    }
    const sizeKey = 'light-year.journal.reading-size';
    const sizeButtons = Array.from(sidebar.querySelectorAll('button[data-reading-size]'));
    function applySize(size) {
      if (!['small','medium','large'].includes(size)) size='medium';
      article.dataset.readingSize=size;
      for (const el of sizeButtons) el.setAttribute('aria-pressed',String(el.dataset.readingSize===size));
    }
    let savedSize = 'medium';
    try { savedSize = localStorage.getItem(sizeKey) || 'medium'; } catch {}
    applySize(savedSize);
    for (const el of sizeButtons) el.addEventListener('click',() => {
      applySize(el.dataset.readingSize);
      try { localStorage.setItem(sizeKey,el.dataset.readingSize); } catch {}
      requestUpdate();
    });
    let queued = false;
    function requestUpdate() {
      if (!queued) { queued = true; requestAnimationFrame(updateProgress); }
    }
    function updateProgress() {
      queued = false;
      const rect = article.getBoundingClientRect();
      const start = window.scrollY + rect.top;
      const end = Math.max(start+1, start + rect.height - innerHeight + 24);
      const value = Math.round(Math.max(0,Math.min(1,(window.scrollY-start+24)/(end-start)))*100);
      progress.value = value;
      percent.value = value + '%';
      let active = -1;
      headings.forEach((heading,index) => {if (heading.getBoundingClientRect().top<=100) active=index;});
      links.forEach((link,index) => {
        if (index===active) link.setAttribute('aria-current','location'); else link.removeAttribute('aria-current');
      });
    }
    window.addEventListener('scroll',requestUpdate,{passive:true});
    window.addEventListener('resize',requestUpdate);
    window.addEventListener('load',requestUpdate);
    if (window.ResizeObserver) new ResizeObserver(requestUpdate).observe(article);
    document.querySelector('#reading-top')?.addEventListener('click',() => window.scrollTo({top:0,behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'}));
    requestUpdate();
  }

  // A deliberately simple thought experiment, not a prediction of the
  // Shanghai ride-hailing market or a simulation of actual waiting times.
  for (const demo of document.querySelectorAll('[data-queue-demo]')) {
    const demand=demo.querySelector('[data-demand]');
    const supply=demo.querySelector('[data-supply]');
    const outDemand=demo.querySelector('[data-demand-value]');
    const outSupply=demo.querySelector('[data-supply-value]');
    const outOne=demo.querySelector('[data-backlog-one]');
    const outTwo=demo.querySelector('[data-backlog-two]');
    const outSlack=demo.querySelector('[data-spare-capacity]');
    function updateQueue() {
      const d=Number(demand.value), c=Number(supply.value);
      outDemand.value=d+(articleLocale==='en'?' rides/hour':' 次/小时');
      outSupply.value=c+(articleLocale==='en'?' rides/hour':' 次/小时');
      outOne.textContent=String(Math.max(0,d-c));
      outTwo.textContent=String(2*Math.max(0,d-c));
      outSlack.textContent=String(Math.max(0,c-d));
    }
    demand.addEventListener('input',updateQueue);
    supply.addEventListener('input',updateQueue);
    updateQueue();
  }
  // A directly opened edition is not an explicit change of site preference.
  readFilters();
  setLanguage(readLanguage());
})();
