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
