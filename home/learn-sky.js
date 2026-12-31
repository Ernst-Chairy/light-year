/* Entrance sky: compositor-only animation and one ephemeral decorative spark. */
(() => {
  const body=document.body, toggle=document.getElementById('library-sky-toggle');
  if(!toggle||!['library','roadmap'].includes(body.dataset.learnSky))return;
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
