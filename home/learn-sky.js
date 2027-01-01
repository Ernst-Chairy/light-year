/* Entrance sky: compositor-only animation and one ephemeral decorative spark. */
(() => {
  const body=document.body, toggle=document.getElementById('library-sky-toggle');
  if(!toggle||!['library','roadmap','roadmap-week','non-life','course'].includes(body.dataset.learnSky))return;
  if(body.dataset.learnSky!=='library'){
    const menu=document.getElementById('library-menu'),mast=document.querySelector('.library-mast'),nav=document.getElementById('library-nav'),year=document.querySelector('.library-footer #year');
    if(year)year.textContent=String(new Date().getFullYear());
    if(menu&&mast&&nav){
      body.classList.add('library-enhanced');
      const state=open=>{mast.classList.toggle('menu-open',open);menu.setAttribute('aria-expanded',String(open))};
      const label=()=>menu.setAttribute('aria-label',document.documentElement.lang.startsWith('zh')?'导航菜单':'Navigation menu');
      menu.addEventListener('click',()=>state(menu.getAttribute('aria-expanded')!=='true'));
      nav.addEventListener('click',e=>{if(e.target.closest('a'))state(false)});
      document.addEventListener('keydown',e=>{if(e.key==='Escape'&&menu.getAttribute('aria-expanded')==='true'){state(false);menu.focus({preventScroll:true})}});
      matchMedia('(max-width:900px)').addEventListener('change',()=>state(false));
      new MutationObserver(label).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
      label();
    }
  }
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  let paused=false, spark=null, timer=0;
  const label=toggle.querySelector('span');
  function paint(){
    body.classList.toggle('library-sky-ready',!reduced.matches);
    body.classList.toggle('library-sky-paused',paused);
    body.classList.toggle('library-sky-hidden',document.hidden);
    toggle.hidden=reduced.matches;
    toggle.setAttribute('aria-pressed',String(paused));
    const zh=document.documentElement.lang.startsWith('zh');
    label.textContent=zh?(paused?'继续星光':'暂停星光'):(paused?'Resume starlight':'Pause starlight');
  }
  toggle.addEventListener('click',()=>{paused=!paused;paint();});
  function clear(){if(spark){spark.remove();spark=null}clearTimeout(timer);}
  reduced.addEventListener('change',()=>{clear();paint()});
  document.addEventListener('visibilitychange',()=>{clear();paint()});
  new MutationObserver(paint).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
  document.addEventListener('click',e=>{
    if(document.hidden||reduced.matches||paused||e.detail===0||!e.target.closest('#main')||
       e.target.closest('a,button,summary,input,select,textarea,label,[role="button"],[contenteditable]')||
       getSelection()?.toString())return;
    clear();
    spark=document.createElement('span');spark.className='library-spark';spark.setAttribute('aria-hidden','true');
    spark.style.left=e.clientX+'px';spark.style.top=e.clientY+'px';body.append(spark);
    timer=setTimeout(clear,700);
  });
  addEventListener('pagehide',clear);
  paint();
})();
