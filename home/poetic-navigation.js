/* Existing menu, route and language controllers own behavior. This only
   gives opt-in headers a truthful glass state on scroll. */
(()=>{
  'use strict';
  const mast=document.querySelector('header[data-poetic-navigation],header[data-poetic-disclosure]');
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

  // No second menu controller. Follow the native disclosure state, watching
  // the actual aria-controls target (including a dynamically built Learn mast).
  let active=null,space=null,observer=null,resizeObserver=null,frame=0,clearTimer=0,closeEpoch=0;
  const clipped=new Set();
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  const clearClip=()=>{for(const el of clipped){el.removeAttribute('data-poetic-menu-foreground');el.style.removeProperty('--poetic-menu-clip')}clipped.clear()};
  function fit(){
    frame=0;if(!active||!space)return;
    const {header,menu}=active;const h=header.getBoundingClientRect(),n=menu.getBoundingClientRect();
    // The menu sits outside the closed mast. Reserve exactly that extra area.
    const extra=Math.max(menu.offsetHeight,Math.ceil(n.bottom-h.bottom));
    space.style.setProperty('--poetic-menu-space',extra+'px');
    // At a scrolled position earlier foreground can still pass behind a sticky
    // mast. Clip just that foreground, never the fixed/absolute background.
    const candidates=[...document.querySelectorAll('main,body > footer,body > .breadcrumbs,body > .course-subnav,body > .shell:has(>.breadcrumbs)')];
    for(const el of candidates){
      if(header.contains(el)||el.contains(header))continue;
      const r=el.getBoundingClientRect();const cut=Math.max(0,Math.min(r.height,n.bottom-r.top));
      if(cut>0&&r.bottom>0&&r.top<n.bottom){el.setAttribute('data-poetic-menu-foreground','');el.style.setProperty('--poetic-menu-clip',cut+'px');clipped.add(el)}
      else if(clipped.has(el)){el.removeAttribute('data-poetic-menu-foreground');el.style.removeProperty('--poetic-menu-clip');clipped.delete(el)}
    }
  }
  function queueFit(){if(!frame)frame=requestAnimationFrame(fit)}
  function close(){
    if(!active)return;
    const {header,menu}=active;header.removeAttribute('data-poetic-disclosure-open');menu.removeAttribute('data-poetic-disclosure-menu');active=null;
    resizeObserver?.disconnect();resizeObserver=null;clearClip();
    if(space){
      const closing=space,epoch=++closeEpoch;
      closing.style.setProperty('--poetic-menu-space','0px');clearTimeout(clearTimer);
      const finish=()=>{
        if(active||space!==closing||epoch!==closeEpoch)return;
        const y=scrollY;closing.remove();space=null;
        // Commit removal while anchoring is disabled, then restore the
        // reading position if the browser moved it when removing the space.
        void document.body.offsetHeight;
        if(Math.abs(scrollY-y)>1)scrollTo({top:y,behavior:'instant'});
        requestAnimationFrame(()=>{if(!active&&!space)document.body.classList.remove('poetic-menu-disclosed')});
      };
      if(reduced.matches){finish();return}
      // Finish the actual height transition, not a wall-clock estimate. Slow
      // devices may render fewer frames; do not yank their content upward.
      void closing.offsetHeight;
      const animations=closing.getAnimations?.().filter(a=>a.transitionProperty==='height')||[];
      if(animations.length)Promise.allSettled(animations.map(a=>a.finished)).then(finish);
      else finish();
      clearTimer=setTimeout(finish,2000);
    }
  }
  function disclose(){
    const header=document.querySelector('header[data-poetic-navigation],header[data-poetic-disclosure]');
    if(!header){close();return}
    const button=header.querySelector('button[aria-controls][aria-expanded="true"]');
    const menu=button&&document.getElementById(button.getAttribute('aria-controls'));
    if(!button||!menu||menu.tagName!=='NAV'||!header.contains(menu)||getComputedStyle(button).display==='none'||getComputedStyle(menu).display==='none'){close();return}
    if(active?.menu===menu){queueFit();return}
    close();clearTimeout(clearTimer);closeEpoch++;
    active={header,menu};header.setAttribute('data-poetic-disclosure-open','');menu.setAttribute('data-poetic-disclosure-menu','');
    document.body.classList.add('poetic-menu-disclosed');
    if(!space){space=document.createElement('div');space.setAttribute('data-poetic-menu-space','');space.setAttribute('aria-hidden','true');header.after(space)}
    // Establish the zero-height state before expanding, avoiding a jump.
    void space.offsetHeight;fit();
    if('ResizeObserver' in window){resizeObserver=new ResizeObserver(queueFit);resizeObserver.observe(menu);resizeObserver.observe(space)}
  }
  observer=new MutationObserver(disclose);
  observer.observe(document.body,{subtree:true,attributes:true,attributeFilter:['aria-expanded']});
  addEventListener('resize',disclose,{passive:true});addEventListener('scroll',queueFit,{passive:true});addEventListener('pageshow',disclose);
  disclose();
})();
