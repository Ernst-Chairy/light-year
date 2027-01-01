/* The Career entrance only. No network, analytics, application or job-data changes. */
(() => {
  const body=document.body, mast=document.querySelector('.voyage-mast'), menu=document.getElementById('voyage-menu'), nav=document.getElementById('voyage-nav'), toggle=document.getElementById('voyage-motion');
  if(body.dataset.section!=='career'||!(body.dataset.gateway==='career'||['radar','paths','projects','cases'].includes(body.dataset.careerRoom))||!mast||!menu||!nav||!toggle)return;
  body.classList.add('voyage-enhanced');
  const reduced=matchMedia('(prefers-reduced-motion: reduce)'),storageKey='light-year.career.motion-paused.v1';
  let paused=false;try{paused=localStorage.getItem(storageKey)==='true'}catch{}
  const zh=()=>document.documentElement.lang.startsWith('zh');
  const title=document.querySelector('.voyage-copyright-year');
  if(title)title.textContent=String(new Date().getFullYear());
  function sync(){
    body.classList.toggle('voyage-ready',!reduced.matches);
    body.classList.toggle('voyage-paused',paused);
    body.classList.toggle('voyage-hidden',document.hidden);
    toggle.hidden=reduced.matches;
    toggle.setAttribute('aria-pressed',String(paused));
    toggle.querySelector('span').textContent=paused?(zh()?'恢复夜海':'Resume the night sea'):(zh()?'暂停夜海':'Pause the night sea');
    menu.setAttribute('aria-label',zh()?'导航菜单':'Navigation menu');
  }
  function close(){menu.setAttribute('aria-expanded','false');mast.classList.remove('menu-open')}
  menu.addEventListener('click',()=>{
    const open=menu.getAttribute('aria-expanded')!=='true';
    menu.setAttribute('aria-expanded',String(open));mast.classList.toggle('menu-open',open);
  });
  nav.addEventListener('click',event=>{if(event.target.closest('a'))close()});
  document.addEventListener('keydown',event=>{if(event.key==='Escape'&&mast.classList.contains('menu-open')){close();menu.focus({preventScroll:true})}});
  toggle.addEventListener('click',()=>{paused=!paused;try{localStorage.setItem(storageKey,String(paused))}catch{}sync()});
  reduced.addEventListener('change',sync);
  document.addEventListener('visibilitychange',sync);
  new MutationObserver(sync).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
  addEventListener('pageshow',sync);sync();
  document.addEventListener('click',event=>{
    if(paused||reduced.matches||document.hidden||event.target.closest('a,button,input,select,textarea,label,summary,[role="button"],.voyage-mast,.voyage-footer')||String(getSelection()))return;
    if(document.querySelectorAll('.voyage-spark').length>=4)return;
    const spark=document.createElement('i');
    spark.className='voyage-spark';spark.setAttribute('aria-hidden','true');
    spark.style.left=event.clientX+'px';spark.style.top=event.clientY+'px';body.append(spark);
    spark.addEventListener('animationend',()=>spark.remove(),{once:true});
    setTimeout(()=>spark.remove(),900);
  });
})();
