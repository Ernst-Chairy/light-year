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
const $=(q,root=document)=>root.querySelector(q);
const $$=(q,root=document)=>Array.from(root.querySelectorAll(q));
const entries=$$(".entry"), sections=$$(".era"), buttons=$$(".era-btn");
const input=$("#search"), region=$("#region"), theme=$("#theme"), result=$("#result"), empty=$("#empty"), language=$("#language");
const trans=$$("[data-en]");
const key="light-year.language";
let era="all", english=false;
trans.forEach(el=>{el.dataset.zh=el.dataset.zh??el.textContent;});
entries.forEach(el=>{el.dataset.search=(el.dataset.search||el.textContent+" "+$$("[data-en]",el).map(n=>n.dataset.en).join(" ")).toLowerCase();});
function refresh(){
  if(!input||!region||!theme||!result||!empty)return;
  const words=input.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
  let count=0;
  entries.forEach(el=>{
    const matchEra=era==="all"||el.dataset.era===era;
    const matchRegion=region.value==="all"||el.dataset.regions.split(" ").includes(region.value);
    const matchTheme=theme.value==="all"||el.dataset.theme===theme.value;
    const matchWords=words.every(word=>el.dataset.search.includes(word));
    el.hidden=!(matchEra&&matchRegion&&matchTheme&&matchWords);
    if(!el.hidden)count++;
  });
  sections.forEach(sec=>{sec.hidden=!$$(".entry",sec).some(el=>!el.hidden);});
  buttons.forEach(btn=>{const selected=btn.dataset.era===era;btn.classList.toggle("active",selected);btn.setAttribute("aria-pressed",String(selected));});
  empty.hidden=count!==0;
  result.textContent=english?count+" historical "+(count===1?"entry":"entries"):count+" 条历史记录";
}
function setLang(value){
  english=value;
  document.documentElement.lang=english?"en":"zh-CN";
  trans.forEach(el=>{el.textContent=english?el.dataset.en:el.dataset.zh;});
  if(input)input.placeholder=english?"People, dates, events…":"人物、年份、事件…";
  language.textContent=english?"中":"EN";
  language.setAttribute("aria-label",english?"切换为中文":"Switch to English");
  refresh();
}
buttons.forEach(btn=>btn.addEventListener("click",()=>{era=btn.dataset.era;refresh();}));
if(region)region.addEventListener("change",refresh);if(theme)theme.addEventListener("change",refresh);if(input)input.addEventListener("input",refresh);
function reset(){if(!region||!theme||!input)return;era="all";region.value="all";theme.value="all";input.value="";refresh();}
if($("#reset"))$("#reset").addEventListener("click",reset);
language.addEventListener("click",()=>{setLang(!english);LightYearLanguage.remember(document.documentElement.lang);});
function revealHash(){
  if(!/^#[ed]\d+$/.test(location.hash))return;
  const el=document.getElementById(location.hash.slice(1));if(!el)return;
  if(location.hash.startsWith("#e"))reset();
  else if(el.tagName==="DETAILS")el.open=true;
  el.scrollIntoView();
}
window.addEventListener("hashchange",revealHash);
english=(document.body?.dataset?.gateway?document.documentElement.lang:LightYearLanguage.read())==="en";
setLang(english);
window.addEventListener("pageshow",()=>{setLang((document.body?.dataset?.gateway?document.documentElement.lang:LightYearLanguage.read())==="en");});
window.addEventListener("storage",event=>{if(event.key===key)setLang((document.body?.dataset?.gateway?document.documentElement.lang:LightYearLanguage.read())==="en");});
revealHash();
})();
