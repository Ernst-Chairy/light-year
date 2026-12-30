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
  const $ = selector => document.querySelector(selector);
  const t = (zh,en) => document.documentElement.lang === 'en' ? en : zh;
  const memory = new Map();
  let persistent = true;
  const save = (key,value) => {
    memory.set(key,value);
    try {localStorage.setItem('light-year.' + key,JSON.stringify(value));}
    catch {persistent = false;}
  };
  function read(key,fallback) {
    if (!persistent && memory.has(key)) return memory.get(key);
    try {return JSON.parse(localStorage.getItem('light-year.'+key)) ?? fallback;}
    catch {return memory.has(key) ? memory.get(key) : fallback;}
  }
  const lab = document.body.dataset.lab;
  const ids = ['orrery','harbor','postcards'];
  const names = [['太阳系轨道仪','Solar orrery'],['雾港纪事','Fogharbor'],['星际明信片','Star mail']];
  const goals = [
    ['在轨道仪中选中三颗不同的行星。','Select three different planets in the orrery.'],
    ['在同一局中，经营港口至少三年。','Run the harbor for three years in one game.'],
    ['为一张星际明信片盖上邮戳。','Stamp your first interplanetary postcard.']
  ];
  const art = [
    '<circle cx="24" cy="24" r="13"/><ellipse cx="24" cy="24" rx="22" ry="6" transform="rotate(-29 24 24)"/><path d="M34 7h7m-3.5-3.5v7"/>',
    '<path d="M24 11v31M13 19h22M6 29q0 9 18 13 18-4 18-13M4 33l2-6 6 3m24 0 6-3 2 6"/><circle cx="24" cy="8" r="4"/>',
    '<rect x="5" y="12" width="38" height="26" rx="3"/><path d="m6 14 18 13 18-13M6 36l13-13m10 0 13 13"/>'
  ];
  const stampIcon = i => '<svg viewBox="0 0 48 48" aria-hidden="true">'+art[i]+'</svg>';
  const passport = document.createElement('dialog');
  passport.className = 'passport-dialog';
  passport.setAttribute('aria-labelledby','pass-title');
  const toast = document.createElement('div');
  toast.setAttribute('role','status');
  toast.className = 'stamp-toast';
  document.body.append(passport,toast);
  let timer;
  function notify(message) {
    toast.textContent = message;
    toast.classList.add('visible');
    clearTimeout(timer);
    timer = setTimeout(()=>toast.classList.remove('visible'),3500);
  }
  const records = () => read('passport.v1',{});
  const count = () => ids.filter(id=>records()?.[id]).length;
  function showProgress(){
    document.querySelectorAll('[data-passport]').forEach(button=>{
      button.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="4" y="2" width="16" height="20" rx="3"/><circle cx="12" cy="10" r="4"/><path d="M8 17h8m-4-11q-3 4 0 8 3-4 0-8ZM8 10h8"/></svg><span>'+t('星旅护照','Passport')+'</span> <b>'+count()+'/3</b>';
      button.setAttribute('aria-label',t('打开星旅护照，已获得','Open passport, collected ')+count()+'/3');
    });
    document.querySelectorAll('[data-destination]').forEach(link=>{
      link.classList.toggle('visited',!!records()?.[link.dataset.destination]);
    });
  }
  function stamp(id){
    if(!ids.includes(id) || records()?.[id])return;
    save('passport.v1',{...records(),[id]:Date.now()});
    showProgress();
    const n = ids.indexOf(id);
    notify(count()===3 ? t('集齐三枚印章，已解锁天文台卡面！','All stamps collected! Observatory artwork unlocked.') :
      t('获得印章 · ','Stamp collected · ')+t(...names[n]));
    document.dispatchEvent(new Event('passportchange'));
  }
  function showBook(){
    const stamps = records();
    passport.innerHTML = '<div class="pass-head"><div><p class="small-caps">LIGHT-YEAR SPACE</p><h2 id="pass-title">'+t('星旅护照','Travel passport')+'</h2></div>'+
      '<button class="icon" type="button" aria-label="'+t('关闭','Close')+'">×</button></div>'+
      '<p>'+t('访问三个世界，解锁隐藏的天文台明信片。','Explore all three worlds to unlock the observatory postcard.')+'</p>'+
      '<div class="pass-pages">'+ids.map((id,i)=>{
        const date = new Date(stamps?.[id]);
        const done = !!stamps?.[id] && Number.isFinite(date.getTime());
        return '<a href="/'+id+'/" class="seal-row '+(done?'earned':'')+'"><span class="seal">'+stampIcon(i)+'</span><div><strong>'+t(...names[i])+'</strong><span>'+
          (done ? t('已收集 · ','Collected · ')+date.toLocaleDateString(t('zh-CN','en-GB')) : t(...goals[i]))+'</span></div></a>';
      }).join('')+'</div>'+
      (count()===3?'<a class="reward" href="/postcards/?scene=observatory">'+t('制作天文台明信片','Make an observatory postcard')+'</a>':'')+
      '<small>'+t(persistent?'印章只保存在当前浏览器。':'浏览器未开启存储，进度只能临时保留。',persistent?'Stamps are saved only in this browser.':'Browser storage is unavailable. Stamps are temporary.')+'</small>';
    passport.querySelector('button').onclick=()=>passport.close();
    passport.showModal();
  }
  document.querySelectorAll('[data-passport]').forEach(b=>b.addEventListener('click',showBook));
  passport.addEventListener('click',e=>{
    if(e.target===passport){
      const r=passport.getBoundingClientRect();
      if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)passport.close();
    }
  });
  addEventListener('pageshow',showProgress);
  addEventListener('storage',e=>{
    if(e.key==='light-year.passport.v1'){
      showProgress();
      document.dispatchEvent(new Event('passportchange'));
    }
  });
  document.addEventListener('lylanguage',showProgress);

  if(lab) {
    const lang = $('#language');
    const labels = [...document.querySelectorAll('[data-en]')].map(el=>[el,el.textContent,el.dataset.en]);
    const titles = [...document.querySelectorAll('[data-label-en]')].map(el=>[el,el.getAttribute('aria-label'),el.dataset.labelEn]);
    function apply(en){
      document.documentElement.lang=en?'en':'zh-CN';
      document.title=t(...names[ids.indexOf(lab)])+' · Light-year Space';
      for(const [el,a,b] of labels)el.textContent=t(a,b);
      for(const [el,a,b] of titles)el.setAttribute('aria-label',t(a,b));
      document.dispatchEvent(new Event('lylanguage'));
    }
    const english=LightYearLanguage.read()==='en';
    apply(english);
    lang.addEventListener('click',()=>{
      apply(document.documentElement.lang!=='en');
      LightYearLanguage.remember(document.documentElement.lang);
    });
    addEventListener('pageshow',event=>{
      if(event.persisted){
        apply(LightYearLanguage.read()==='en');
      }
    });
  }
  showProgress();
  window.LY = {$,t,read,save,stamp,count,notify};
})();
