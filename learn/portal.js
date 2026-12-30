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
  const key='light-year.language';
  const button=document.getElementById('language');
  const labels=Array.from(document.querySelectorAll('[data-en]'),el=>[el,el.dataset.zh||el.textContent,el.dataset.en]);
  const host=location.hostname;
  const isPublic=host==='learn.light-year.space'||host==='www.light-year.space'||host==='light-year.space';
  const course=isPublic?'https://learn.light-year.space/non-life/':'/learn/non-life/';
  document.querySelectorAll('[data-course-link]').forEach(a=>{a.href=course});
  document.querySelectorAll('[data-japanese-link]').forEach(a=>{a.href=isPublic?'https://learn.light-year.space/japanese/':'/learn/japanese/'});
  document.querySelectorAll('[data-english-link]').forEach(a=>{a.href=isPublic?'https://learn.light-year.space/english/':'/learn/english/'});
  document.querySelectorAll('[data-excel-link]').forEach(a=>{a.href=isPublic?'https://learn.light-year.space/excel/':'/learn/excel/'});
  document.querySelectorAll('[data-pm-link]').forEach(a=>{a.href=isPublic?'https://learn.light-year.space/project-management/':'/learn/project-management/'});
  document.querySelectorAll('[data-sql-link]').forEach(a=>{a.href=isPublic?'https://learn.light-year.space/sql/':'/learn/sql/'});
  document.querySelectorAll('[data-python-link]').forEach(a=>{a.href=isPublic?'https://learn.light-year.space/python/':'/learn/python/'});
  document.querySelectorAll('[data-powerbi-link]').forEach(a=>{a.href=isPublic?'https://learn.light-year.space/power-bi/':'/learn/power-bi/'});
  const legacy=new Set(['#overview','#modules','#normal','#lab','#practice','#sprint']);
  function legacyRoute(){if(legacy.has(location.hash))location.replace(course+location.hash);}
  window.addEventListener('hashchange',legacyRoute);
  legacyRoute();
  let english=false;
  function useLanguage(value){english=value;document.documentElement.lang=value?'en':'zh-CN';for(const [el,zh,en] of labels)el.textContent=value?en:zh;button.textContent=value?'中':'EN';button.setAttribute('aria-label',value?'切换为中文':'Switch to English');}
  function readLanguage(){return (document.body.dataset.gateway?document.documentElement.lang:LightYearLanguage.read())==='en';}
  button.addEventListener('click',()=>{useLanguage(!english);LightYearLanguage.remember(document.documentElement.lang);});
  window.addEventListener('pageshow',()=>useLanguage(readLanguage()));
  window.addEventListener('storage',e=>{if(e.key===key)useLanguage(readLanguage());});
  useLanguage(readLanguage());
})();
