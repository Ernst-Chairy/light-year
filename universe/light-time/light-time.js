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
  "use strict";
  const c = 299792.458; // km/s
  const year = 365.25 * 86400;
  const series = [
    {zh:"地球 ↔ 月球",en:"Earth ↔ Moon",km:384400},
    {zh:"地球 ↔ 火星（近）",en:"Earth ↔ Mars, near",km:54600000},
    {zh:"太阳 ↔ 地球",en:"Sun ↔ Earth",km:149597870.7},
    {zh:"地球 ↔ 火星（远）",en:"Earth ↔ Mars, far",km:400200000},
    {zh:"地球 ↔ 海王星",en:"Earth ↔ Neptune",km:4500000000},
    {zh:"地球 ↔ 比邻星",en:"Earth ↔ Proxima",km:4.24*year*c}
  ];
  const $=id=>document.getElementById(id);
  let selected=0;
  const doc=document.documentElement;
  const fmt=t=>{
    if(t<60)return t.toFixed(2)+" s";
    if(t<3600){const sec=Math.round(t);return Math.floor(sec/60)+" min "+sec%60+" s";}
    if(t<86400){const min=Math.round(t/60);return Math.floor(min/60)+" h "+min%60+" min";}
    return (t/year).toFixed(2)+(doc.lang==="en"?" yr":" 年");
  };
  const buttons=series.map((item,index)=>{
    const b=document.createElement("button");
    b.type="button";
    b.className="light-row";
    b.dataset.index=String(index);
    b.setAttribute("aria-pressed",String(index===selected));
    const zh=document.createElement("span");zh.lang="zh-CN";zh.textContent=item.zh;
    const en=document.createElement("span");en.lang="en";en.textContent=item.en;
    const label=document.createElement("span");label.append(zh,en);
    const time=document.createElement("span");time.className="time";
    const track=document.createElement("span");track.className="light-track";track.setAttribute("aria-hidden","true");
    // Domain = 1 second to 10^8.2 seconds, final point just below the edge.
    // Axis labels use integer decades 0, 2, 4, 6, 8, with 0.2 decades of padding.
    track.style.setProperty("--position",(Math.log10(item.km/c)/8.2*100)+"%");
    b.append(label,time,track);
    b.addEventListener("click",()=>{selected=index;render()});
    $("light-rows").append(b);
    return {b,time};
  });
  function render(){
    const item=series[selected];
    buttons.forEach(({b,time},index)=>{b.setAttribute("aria-pressed",String(index===selected));time.textContent=fmt(series[index].km/c)});
    $("distance-value").textContent=(selected===5?"≈ 4.01 × 10¹³":new Intl.NumberFormat(doc.lang,{maximumFractionDigits:0}).format(Math.round(item.km)))+" km";
    $("one-way").textContent=fmt(item.km/c);$("round-trip").textContent=fmt(2*item.km/c);
    const mars=Number($("mars-distance").value);
    $("mars-value").textContent=mars.toFixed(1);
    $("mars-one").textContent=fmt(mars*1e6/c);$("mars-two").textContent=fmt(2*mars*1e6/c);
  }
  function language(lang){
    doc.lang=lang;
    $("language").textContent=lang==="en"?"中文":"English";
    $("language").setAttribute("aria-label",lang==="en"?"Switch to Chinese":"切换为英文");
    render();
  }
  language(LightYearLanguage.read());
  $("language").addEventListener("click",()=>{const next=doc.lang==="en"?"zh-CN":"en";LightYearLanguage.remember(next);language(next);});
  $("mars-distance").addEventListener("input",render);
})();
