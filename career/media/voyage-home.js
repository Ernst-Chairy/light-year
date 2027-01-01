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

/* Closed mast reading edge, Career only. No layout wrapper or alternate
   scrolling container: sticky radar filters, forms and fixed sea stay native. */
(()=>{
  'use strict';
  const body=document.body,mast=body.querySelector('header#career-poetic-mast[data-poetic-navigation]');
  if(body.dataset.section!=='career'||!body.classList.contains('voyage-enhanced')||!mast||!window.CSS?.supports?.('clip-path','inset(1px)'))return;
  // Only direct scrollable foreground. In particular never cut .voyage-stage,
  // the mast, the accessibility skip link or the shared mobile disclosure space.
  const roots=[...body.children].filter(el=>el.matches('main,.voyage-room-actions,aside.voyage-utility,footer.voyage-footer'));
  const radar=roots.find(el=>el.matches('main.radar'));
  const list=radar?.querySelector(':scope > .job-list');
  // Radar is an independently sticky controls strip followed by a tall register.
  // Clipping the entire main would create a new compositing/stacking context
  // around those controls and every result. Treat its direct blocks and result
  // cards as individual foreground instead. Keep the list's own border geometry.
  function readingBlocks(){
    return roots.flatMap(el=>el===radar?[...el.children].flatMap(child=>child===list?[...child.children]:[child]):[el]);
  }
  const clips=new Map();
  let frame=0,focusFrame=0;
  const menuOpen=()=>body.classList.contains('poetic-menu-disclosed')||mast.hasAttribute('data-poetic-disclosure-open')||mast.querySelector('#voyage-menu[aria-expanded="true"]');
  const boundary=()=>Math.max(0,mast.getBoundingClientRect().bottom);
  const overlay=()=>[
    ...document.querySelectorAll('dialog[open],[role="dialog"][aria-modal="true"]:not([hidden])'),
    ...(CSS.supports('selector(:popover-open)')?document.querySelectorAll(':popover-open'):[ ])
  ];
  function setClip(el,cut){
    if((clips.get(el)||0)===cut)return;
    if(cut>0){el.setAttribute('data-career-reading-edge','');el.style.setProperty('--career-reading-cut',cut+'px');clips.set(el,cut);}
    else{el.removeAttribute('data-career-reading-edge');el.style.removeProperty('--career-reading-cut');clips.delete(el);}
  }
  function fit(){
    frame=0;
    const edge=boundary();
    if(menuOpen()||scrollY<=1||edge<=0||edge>innerHeight/2){
      for(const el of clips.keys())setClip(el,0);
      list?.removeAttribute('data-career-list-border-under-mast');
      return;
    }
    const active=document.activeElement;
    const focus=active&&active!==body&&active.getBoundingClientRect();
    const overlays=overlay();
    // Geometry first, paint-only writes second. A focused control is always
    // visible during manual scrolling; never scroll the user to force a clip.
    const blocks=readingBlocks();
    const listTop=list?.getBoundingClientRect().top;
    const cuts=blocks.map(el=>{
      const r=el.getBoundingClientRect();
      if(r.bottom<=0||r.top>=edge||r.height<=0)return [el,0];
      const focused=active!==el&&el.contains(active)&&focus&&focus.top<edge&&focus.bottom>0;
      const openOverlay=overlays.some(o=>el.contains(o));
      const fixed=getComputedStyle(el).position==='fixed';
      return [el,!focused&&!openOverlay&&!fixed&&r.bottom>0&&r.top<edge?Math.max(0,Math.min(Math.ceil(r.height),Math.ceil(edge-r.top))):0];
    });
    for(const el of clips.keys())if(!blocks.includes(el))setClip(el,0);
    for(const [el,cut] of cuts)setClip(el,cut);
    if(list)list.toggleAttribute('data-career-list-border-under-mast',listTop>=0&&listTop<edge);
  }
  function queue(){if(!frame)frame=requestAnimationFrame(fit)}
  // A newly focused keyboard control can otherwise land behind the mast.
  // Reveal just that control when needed; ordinary manual scrolling is untouched.
  body.addEventListener('focusin',event=>{
    const target=event.target;
    if(!roots.some(el=>el!==target&&el.contains(target)))return;
    if(focusFrame)cancelAnimationFrame(focusFrame);
    focusFrame=requestAnimationFrame(()=>{
      focusFrame=0;
      if(menuOpen()||target!==document.activeElement||overlay().some(o=>o.contains(target)))return;
      const r=target.getBoundingClientRect(),edge=boundary();
      if(r.bottom>0&&r.top<edge+6&&edge<innerHeight/2)
        scrollBy({top:r.top-edge-8,behavior:'instant'});
      queue();
    });
    queue();
  });
  body.addEventListener('focusout',queue);
  body.addEventListener('input',queue);
  body.addEventListener('change',queue);
  body.addEventListener('toggle',queue,true);
  body.addEventListener('close',queue,true);
  addEventListener('scroll',queue,{passive:true});
  addEventListener('resize',queue,{passive:true});
  addEventListener('pageshow',queue);
  addEventListener('hashchange',queue);
  const observer=new MutationObserver(queue);
  observer.observe(mast,{attributes:true,subtree:true,attributeFilter:['data-poetic-disclosure-open','aria-expanded']});
  observer.observe(body,{attributes:true,attributeFilter:['class']});
  // A dismissed overlay can be removed before its queued native toggle event
  // bubbles. Refit on insertion/removal and actual overlay visibility changes;
  // this also covers a same-height workbench list reorder after sorting.
  const contentObserver=new MutationObserver(queue);
  contentObserver.observe(body,{subtree:true,childList:true,attributes:true,attributeFilter:['open','popover','aria-modal','hidden']});
  if('ResizeObserver' in window){const resize=new ResizeObserver(queue);resize.observe(mast);for(const el of roots)resize.observe(el);}
  queue();
})();
