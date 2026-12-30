// Native landing routes; in-place language changes keep current browser state.
(() => {
  const body=document.body, section=body.dataset.gateway;
  if(!section)return;
  const button=document.querySelector('#language,#blog-language');
  if(!button)return;
  const host=section==='blog'?'journal':section;
  const prefix=location.hostname===host+'.light-year.space'?'/' : '/'+section+'/';
  button.addEventListener('click',()=>{
    const toChinese=document.documentElement.lang==='en';
    const next=prefix+(toChinese?'zh/':'');
    history.replaceState(history.state,'',next+location.search+location.hash);
    for(const a of document.querySelectorAll('a[href]')){
      const raw=a.getAttribute('href');
      if(/^https:\/\/(?:www\.)?light-year\.space\/(?:zh\/)?$/.test(raw))a.href=raw.replace(/(?:zh\/)?$/,'')+(toChinese?'zh/':'');
    }
    const canonical=document.querySelector('link[rel=canonical]');
    if(canonical)canonical.href='https://'+host+'.light-year.space/'+(toChinese?'zh/':'');
  },true);
})();
