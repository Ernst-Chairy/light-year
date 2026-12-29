(() => {
  'use strict';
  const key='light-year.language';
  const b=document.getElementById('language');
  const labels=Array.from(document.querySelectorAll('[data-en]'),e=>[e,e.textContent,e.dataset.en]);
  let en=false;
  function read(){try{return localStorage.getItem(key)==='en'}catch{return false}}
  function use(value){
    en=value;document.documentElement.lang=en?'en':'zh-CN';
    for(const [e,zh,english] of labels)e.textContent=en?english:zh;
    document.title=(en?document.body.dataset.titleEn:document.body.dataset.titleZh)+' · Light-Year Learn';
    b.textContent=en?'中':'EN';b.setAttribute('aria-label',en?'切换为中文':'Switch to English');
  }
  b.addEventListener('click',()=>{use(!en);try{localStorage.setItem(key,document.documentElement.lang)}catch{}});
  addEventListener('pageshow',()=>use(read()));
  addEventListener('storage',e=>{if(e.key===key)use(read())});
  use(read());
})();
