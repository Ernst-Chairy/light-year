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
 const langKey='light-year.language', progressKey='light-year.career-roadmap.v1';
 const valid=new Set([1,2,4,5,6,7,8,9,11,12,13,14,15,16,18,19,20,21,22,23,25,26,27,28]);
 const button=document.getElementById('language');
 const labels=Array.from(document.querySelectorAll('[data-en]'),x=>[x,x.textContent,x.dataset.en]);
 const checks=Array.from(document.querySelectorAll('input[data-day]'));
 let en=false,done=new Set();
 function load(){try{const v=JSON.parse(localStorage.getItem(progressKey)||'[]');return new Set(Array.isArray(v)?v.filter(d=>valid.has(d)):[])}catch{return new Set()}}
 function save(){try{localStorage.setItem(progressKey,JSON.stringify([...done].sort((a,b)=>a-b)))}catch{}}
 function refresh(){document.getElementById('road-count').textContent=done.size+' / 24';document.getElementById('road-meter').value=done.size;
  for(const el of document.querySelectorAll('[data-week]')){const w=Number(el.dataset.week);el.textContent=[...done].filter(d=>d>(w-1)*7&&d<=w*7).length+' / 6'}
  for(const el of checks){el.checked=done.has(Number(el.dataset.day));el.closest('.road-day').classList.toggle('done',el.checked)}
 }
 function readLang(){return LightYearLanguage.read()==='en'}
 function use(value){en=value;document.documentElement.lang=en?'en':'zh-CN';for(const [el,zh,english] of labels)el.textContent=en?english:zh;button.textContent=en?'中':'EN';button.setAttribute('aria-label',en?'切换为中文':'Switch to English');document.title=(en?document.body.dataset.titleEn:document.body.dataset.titleZh)+' · Light-Year Learn'}
 button.addEventListener('click',()=>{use(!en);LightYearLanguage.remember(document.documentElement.lang)});
 for(const el of checks)el.addEventListener('change',()=>{const d=Number(el.dataset.day);if(!valid.has(d))return;if(el.checked)done.add(d);else done.delete(d);save();refresh()});
 addEventListener('pageshow',()=>{done=load();refresh();use(readLang())});
 addEventListener('storage',e=>{if(e.key===progressKey){done=load();refresh()}if(e.key===langKey)use(readLang())});
 done=load();refresh();use(readLang());
})();

/* Load the local-only reading marker on published Learn pages; no course logic changes. */
if(location.protocol==='https:'&&location.hostname==='learn.light-year.space'){
  const marker=document.createElement('script');marker.src='/home/learn-reading.js';document.head.append(marker);
}
