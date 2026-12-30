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
    // Domain preference exists only after a deliberate language-button click.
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
  globalThis.LightYearLanguage = Object.freeze({read, remember, deviceLanguage});
})();
/* END shared language preference (generated) */
(() => {
  'use strict';
  const key='light-year.language';
  const b=document.getElementById('language');
  const labels=Array.from(document.querySelectorAll('[data-en]'),e=>[e,e.textContent,e.dataset.en]);
  let en=false;
  function read(){return LightYearLanguage.read()==='en'}
  function use(value){
    en=value;document.documentElement.lang=en?'en':'zh-CN';
    for(const [e,zh,english] of labels)e.textContent=en?english:zh;
    document.title=(en?document.body.dataset.titleEn:document.body.dataset.titleZh)+' · Light-Year Learn';
    b.textContent=en?'中':'EN';b.setAttribute('aria-label',en?'切换为中文':'Switch to English');
  }
  b.addEventListener('click',()=>{use(!en);LightYearLanguage.remember(document.documentElement.lang)});
  addEventListener('pageshow',()=>use(read()));
  addEventListener('storage',e=>{if(e.key===key)use(read())});
  use(read());
})();
