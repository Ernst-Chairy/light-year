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
(() => {"use strict";
const $=s=>document.querySelector(s), all=s=>[...document.querySelectorAll(s)];
const get=(key,fallback)=>{try{return JSON.parse(localStorage.getItem(key))??fallback;}catch(_){return fallback;}};
const put=(key,value)=>{try{localStorage.setItem(key,JSON.stringify(value));}catch(_){}};
const lang=$("#language");
function setLanguage(next){document.documentElement.lang=next;lang.textContent=next==="en"?"中文":"English";lang.setAttribute("aria-label",next==="en"?"Switch to Chinese":"切换英文");}
setLanguage(LightYearLanguage.read());lang.addEventListener("click",()=>{const next=document.documentElement.lang==="en"?"zh-CN":"en";LightYearLanguage.remember(next);setLanguage(next);});
const checks=all(".done-check"),stored=get("light-year-learn-reviewed",[]), reviewed=new Set(Array.isArray(stored)?stored:[]);
function progress(){let selected=checks.filter(c=>c.checked), pct=selected.reduce((sum,c)=>sum+Number(c.dataset.weight),0);$("#count").textContent=selected.length+" / "+checks.length;$("#percent").textContent=pct+"%";$("#progress").value=pct;put("light-year-learn-reviewed",selected.map(c=>c.dataset.id));}
checks.forEach(c=>{c.checked=reviewed.has(c.dataset.id);c.addEventListener("change",progress);});progress();
$("#reset").addEventListener("click",()=>{checks.forEach(c=>{c.checked=false;});progress();});
const topics=all(".course"), search=$("#search");let active="all";
function apply(){let term=search.value.trim().toLowerCase(), num=/^\d{1,3}$/.test(term)?Number(term):null, visible=0;
topics.forEach(t=>{const match=t.querySelector("small").textContent.match(/(\d{3})[–-](\d{3})|(\d{3})$/);let rangeMatch=false;if(num!==null&&match){rangeMatch=match[3]?num===Number(match[3]):num>=Number(match[1])&&num<=Number(match[2]);}let show=(active==="all"||active===t.dataset.group)&&(rangeMatch||t.dataset.search.includes(term));t.hidden=!show;if(show)visible++;});$("#empty").hidden=visible>0;all(".filter").forEach(b=>{const selected=b.dataset.filter===active;b.classList.toggle("active",selected);b.setAttribute("aria-pressed",String(selected));});}
all(".filter").forEach(b=>b.addEventListener("click",()=>{active=b.dataset.filter;apply();}));all("[data-group-link]").forEach(a=>a.addEventListener("click",()=>{active=a.dataset.groupLink;search.value="";apply();}));search.addEventListener("input",apply);
window.addEventListener("hashchange",()=>{const t=topics.find(c=>"#"+c.id===location.hash);if(t&&t.hidden){active="all";search.value="";apply();t.scrollIntoView();}});
function values(form, keys){return keys.map(key=>Number(form.elements.namedItem(key).value));}
function bind(form,handler){form.addEventListener("submit",e=>{e.preventDefault();if(form.reportValidity())handler(form);});}
bind($("#claim-calc"),f=>{const [x,d,c,u]=values(f,["x","d","c","u"]);$("#claim-out").textContent=Math.min(c/100*Math.max(0,x-d),u).toFixed(2);});
const beta=$("#beta-calc"), ss=beta.elements.namedItem("s"), nn=beta.elements.namedItem("n");
function validateBeta(){const invalid=Number(ss.value)>Number(nn.value);ss.setCustomValidity(invalid?(document.documentElement.lang==="en"?"Claims must not exceed trials.":"出险数不能大于样本数。"):"");}
ss.addEventListener("input",validateBeta);nn.addEventListener("input",validateBeta);
bind(beta,f=>{validateBeta();if(!f.reportValidity())return;const [a,b,n,s]=values(f,["a","b","n","s"]);const ap=a+s,bp=b+n-s;$("#beta-out").textContent="Beta("+Number(ap.toFixed(6))+", "+Number(bp.toFixed(6))+") · "+(ap/(ap+bp)).toFixed(6);$("#predict-out").textContent=(bp*(bp+1)/((ap+bp)*(ap+bp+1))).toFixed(6);});
bind($("#cred-calc"),f=>{const [z,k,n,cv]=values(f,["z","k","n","cv"]);const n0=(z/(k/100))**2*(1+cv**2);$("#cred-out").textContent=n0.toFixed(2)+" ("+Math.ceil(n0)+") · "+Math.min(1,Math.sqrt(n/n0)).toFixed(6);});
})();
