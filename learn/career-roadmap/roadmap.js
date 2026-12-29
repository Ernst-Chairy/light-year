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
 function readLang(){try{return localStorage.getItem(langKey)==='en'}catch{return false}}
 function use(value){en=value;document.documentElement.lang=en?'en':'zh-CN';for(const [el,zh,english] of labels)el.textContent=en?english:zh;button.textContent=en?'中':'EN';button.setAttribute('aria-label',en?'切换为中文':'Switch to English');document.title=(en?document.body.dataset.titleEn:document.body.dataset.titleZh)+' · Light-Year Learn'}
 button.addEventListener('click',()=>{use(!en);try{localStorage.setItem(langKey,document.documentElement.lang)}catch{}});
 for(const el of checks)el.addEventListener('change',()=>{const d=Number(el.dataset.day);if(!valid.has(d))return;if(el.checked)done.add(d);else done.delete(d);save();refresh()});
 addEventListener('pageshow',()=>{done=load();refresh();use(readLang())});
 addEventListener('storage',e=>{if(e.key===progressKey){done=load();refresh()}if(e.key===langKey)use(readLang())});
 done=load();refresh();use(readLang());
})();
