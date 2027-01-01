/* Existing menu, route and language controllers own behavior. This only
   gives opt-in headers a truthful glass state on scroll. */
(()=>{
  'use strict';
  const mast=document.querySelector('[data-poetic-navigation]');
  if(!mast)return;
  let scheduled=false;
  function update(){scheduled=false;mast.classList.toggle('scrolled',scrollY>32)}
  function schedule(){if(!scheduled){scheduled=true;requestAnimationFrame(update)}}
  window.addEventListener('scroll',schedule,{passive:true});
  window.addEventListener('pageshow',schedule);
  if(document.body.dataset.edition==='explore'){
    const measure=()=>document.body.style.setProperty('--poetic-mast-height',mast.getBoundingClientRect().height+'px');
    measure();
    if('ResizeObserver' in window)new ResizeObserver(measure).observe(mast);
  }
  update();
})();
