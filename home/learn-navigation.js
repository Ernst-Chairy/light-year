/* The existing course controller creates its live mast and moves the original
   course nav below it. Opt in those actual elements after its deferred run.
   No labels, destinations, language, menu or study controls are changed. */
(()=>{
  'use strict';
  const mast=document.querySelector('header.library-mast')||document.querySelector('header[data-poetic-navigation]');
  if(!mast)return;
  mast.setAttribute('data-poetic-navigation','');
  const sub=document.querySelector('.course-subnav');
  if(sub)sub.setAttribute('data-poetic-navigation','');
  const navs=[mast.querySelector('nav'),sub?.querySelector('nav')].filter(Boolean);
  const norm=path=>path.replace(/^\/learn(?=\/|$)/,'').replace(/\/index\.html$/,'/').replace(/([^/])$/,'$1/')||'/';
  function sync(){
    for(const nav of navs){
      for(const link of nav.querySelectorAll('a[href]')){
        const target=new URL(link.href,location.href);
        const sameHost=target.host===location.host||target.hostname==='learn.light-year.space';
        const samePath=sameHost&&norm(target.pathname)===norm(location.pathname);
        const current=samePath&&(target.hash?target.hash===location.hash:!location.hash||nav!==mast.querySelector('#library-nav')||!nav.querySelector('a[href*="#"]'));
        if(current)link.setAttribute('aria-current',target.hash?'location':'page');
        else link.removeAttribute('aria-current');
      }
    }
  }
  // Language swaps update existing hrefs; mark only the real current route,
  // not a parent course or default first item.
  const observer=new MutationObserver(sync);
  observer.observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
  for(const nav of navs)observer.observe(nav,{subtree:true,attributes:true,attributeFilter:['href']});
  addEventListener('hashchange',sync);addEventListener('pageshow',sync);sync();
})();

/* Closed transparent mast: keep the foreground on its own side of the reading
   edge without changing the mast, scroll container or fixed sky. The mobile
   disclosure has its own established push-flow and remains in charge while open. */
(()=>{
  'use strict';
  const body=document.body,mast=body.querySelector('header.library-mast[data-poetic-navigation]');
  if(!mast||!body.dataset.learnSky||!window.CSS?.supports?.('clip-path','inset(1px)'))return;
  const foreground=[...body.children].filter(e=>e.matches('main,footer,.breadcrumbs,.course-subnav')||(e.classList.contains('shell')&&[...e.children].some(child=>child.classList.contains('breadcrumbs')))).flatMap(el=>{
    // The catalogue's landscape is an authored moving illustration. Keep it
    // visible through the mast; only its copy, control and actual shelves
    // are foreground. This avoids drawing a sharp art seam below the mast.
    if(body.dataset.learnSky==='library'&&el.matches('main'))
      return [...el.querySelectorAll('.library-hero-inner,.library-hero > #library-sky-toggle,.library-floor')];
    return [el];
  });
  const clips=new Map();
  let frame=0,focusFrame=0;
  const open=()=>body.classList.contains('poetic-menu-disclosed')||mast.hasAttribute('data-poetic-disclosure-open')||mast.querySelector('#library-menu[aria-expanded="true"]');
  const boundary=()=>Math.max(0,mast.getBoundingClientRect().bottom);
  function setClip(el,cut){
    if((clips.get(el)||0)===cut)return;
    if(cut>0){el.setAttribute('data-learn-reading-edge','');el.style.setProperty('--learn-reading-cut',cut+'px');clips.set(el,cut);}
    else{el.removeAttribute('data-learn-reading-edge');el.style.removeProperty('--learn-reading-cut');clips.delete(el);}
  }
  function fit(){
    frame=0;
    const edge=boundary();
    // No intervention at the entry, in the shared disclosed menu, or on a
    // viewport too short to offer a meaningful remaining reading area.
    if(open()||scrollY<=1||edge<=0||edge>innerHeight/2){for(const el of clips.keys())setClip(el,0);return}
    const active=document.activeElement;
    const focus=active&&active!==body&&active.getBoundingClientRect();
    const modal=document.querySelector('dialog[open],[role="dialog"][aria-modal="true"]:not([hidden])');
    const popover=CSS.supports('selector(:popover-open)')&&document.querySelector(':popover-open');
    // Read geometry in one pass; the writes below change painting only.
    const cuts=foreground.map(el=>{
      const r=el.getBoundingClientRect();
      // A focused individual control never disappears while the reader
      // manually scrolls. In this case prefer the original transparent mast
      // and temporarily allow overlap rather than yanking the page.
      const focused=(active!==el||el.matches('button,a,input,select,textarea,summary'))&&el.contains(active)&&focus&&focus.top<edge&&focus.bottom>0;
      const overlay=(modal&&el.contains(modal))||(popover&&el.contains(popover));
      return [el,!focused&&!overlay&&r.bottom>0&&r.top<edge?Math.max(0,Math.min(Math.ceil(r.height),Math.ceil(edge-r.top))):0];
    });
    for(const [el,cut] of cuts)setClip(el,cut);
  }
  function queue(){if(!frame)frame=requestAnimationFrame(fit)}
  // Native tab/in-page focus can otherwise land behind a sticky transparent
  // mast. Reveal only newly focused individual controls already in view;
  // never force a reading position during ordinary scrolling.
  body.addEventListener('focusin',e=>{
    const target=e.target;
    if(!foreground.some(el=>(el!==target||el.matches('button,a,input,select,textarea,summary'))&&el.contains(target)))return;
    if(focusFrame)cancelAnimationFrame(focusFrame);
    focusFrame=requestAnimationFrame(()=>{
      focusFrame=0;if(open()||target!==document.activeElement)return;
      const r=target.getBoundingClientRect(),edge=boundary();
      if(r.bottom>0&&r.top<edge+6&&edge<innerHeight/2)
        scrollBy({top:r.top-edge-8,behavior:'instant'});
      queue();
    });
    queue();
  });
  body.addEventListener('focusout',queue);
  body.addEventListener('toggle',queue,true);
  body.addEventListener('close',queue,true);
  addEventListener('scroll',queue,{passive:true});
  addEventListener('resize',queue,{passive:true});
  addEventListener('pageshow',queue);
  addEventListener('hashchange',queue);
  const observer=new MutationObserver(queue);
  observer.observe(mast,{attributes:true,subtree:true,attributeFilter:['data-poetic-disclosure-open','aria-expanded']});
  observer.observe(body,{attributes:true,attributeFilter:['class']});
  if('ResizeObserver' in window){const resize=new ResizeObserver(queue);resize.observe(mast);for(const el of foreground)resize.observe(el);}
  queue();
})();
