/* Ambient sky is decoration only: no application state or scientific models
   are changed. Respect OS reduced-motion; pause state follows this project. */
(() => {
  'use strict';
  const b=document.body, button=document.querySelector('.solar-motion');
  if(!button||!b.matches('[data-solar-room]'))return;
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  const key='light-year.solar-sky-paused';
  let paused=false;
  try{paused=localStorage.getItem(key)==='true'}catch{}
  function update(){
    const stop=paused||reduced.matches;
    const zh=document.documentElement.lang.startsWith('zh');
    const label=zh?'暂停星空动效':'Pause ambient sky';
    b.dataset.solarMotion=stop?'paused':'running';
    button.setAttribute('aria-label',label);
    button.setAttribute('aria-pressed',String(stop));
    button.disabled=reduced.matches;
    button.title=reduced.matches?(zh?'系统已启用减少动态效果':'Reduced motion is enabled'):(stop?(zh?'恢复星空动效':'Resume ambient sky'):label);
  }
  button.addEventListener('click',()=>{
    paused=!paused;
    try{localStorage.setItem(key,String(paused))}catch{}
    update();
  });
  reduced.addEventListener('change',update);
  new MutationObserver(update).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
  update();
})();
