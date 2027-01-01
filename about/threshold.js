/* About adapter for the shared Home sky, embedded by sync_portal_assets.py. */
  const host=document.querySelector('.about-nightscape');
  const painting=host?.querySelector('img');
  const button=document.getElementById('about-motion');
  if(!host||!painting||!button)return;
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  let paused=reduced.matches,choice=false,artFrame=0,artPointer=0;
  const motionEnabled=()=>!paused;
  function positionPainting(){
    artFrame=0;if(!painting.complete||!painting.naturalHeight)return;
    const extent=Math.max(1,document.documentElement.scrollHeight-innerHeight);
    const progress=Math.max(0,Math.min(1,scrollY/extent));
    if(paused&&host.dataset.progress!==undefined)return;
    const distance=Math.max(0,painting.offsetHeight-innerHeight);
    host.style.setProperty('--art-y',(-distance*progress*.88).toFixed(2)+'px');
    host.style.setProperty('--art-x',artPointer.toFixed(2)+'px');host.dataset.progress=progress.toFixed(3);
  }
  const schedule=()=>{if(!artFrame)artFrame=requestAnimationFrame(positionPainting)};
  function sync(){
    const zh=document.documentElement.lang.startsWith('zh');
    button.setAttribute('aria-pressed',String(paused));
    button.querySelector('.motion-glyph').textContent=paused?'▶':'Ⅱ';
    button.querySelector('.motion-label').textContent=paused?(zh?'恢复夜色':'Resume night'):(zh?'暂停夜色':'Pause night');
    host.dataset.motion=paused?'paused':'playing';
    document.body.dataset.starlight=paused?'off':'on';
    document.dispatchEvent(new Event('starlightchange'));schedule();
  }
  button.addEventListener('click',()=>{choice=true;paused=!paused;sync()});
  reduced.addEventListener('change',e=>{if(!choice||e.matches){paused=e.matches;sync()}});
  window.addEventListener('scroll',schedule,{passive:true});
  window.addEventListener('resize',schedule,{passive:true});
  document.addEventListener('pointermove',e=>{if(e.pointerType==='mouse'&&!paused&&!reduced.matches){artPointer=(e.clientX/Math.max(1,innerWidth)-.5)*14;schedule()}},{passive:true});
  painting.decode().then(()=>{host.dataset.ready='true';button.hidden=false;sync()}).catch(()=>{button.hidden=false;sync()});
  schedule();
