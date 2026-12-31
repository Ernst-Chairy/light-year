/* The project portal's static navigation and painting scroll.
   The standard starlight animation and pointer response are embedded directly
   from nightfall.js at build time. */
  const backdrop=document.querySelector('#night-backdrop');
  const painting=backdrop?.querySelector('img');
  let scrollFrame=0,artPointer=0;
  const fine=matchMedia('(pointer: fine)');
  function positionPainting(){
    scrollFrame=0;
    if(!backdrop||!painting||!painting.complete||!painting.naturalHeight)return;
    const enabled=motionEnabled()&&!reduced.matches;
    const extent=Math.max(1,document.documentElement.scrollHeight-innerHeight);
    const progress=Math.max(0,Math.min(1,scrollY/extent));
    const distance=Math.max(0,painting.offsetHeight-innerHeight);
    backdrop.style.setProperty('--art-y',(-distance*(enabled?progress:0)).toFixed(2)+'px');
    backdrop.style.setProperty('--art-x',(enabled&&fine.matches?artPointer:0).toFixed(2)+'px');
    backdrop.dataset.progress=(enabled?progress:0).toFixed(3);
  }
  function schedulePainting(){if(!scrollFrame)scrollFrame=requestAnimationFrame(positionPainting);}
  window.addEventListener('scroll',schedulePainting,{passive:true});
  window.addEventListener('resize',schedulePainting,{passive:true});
  painting?.addEventListener('load',schedulePainting);
  document.addEventListener('starlightchange',schedulePainting);
  reduced.addEventListener('change',schedulePainting);
  document.fonts?.ready.then(schedulePainting);
  document.addEventListener('pointermove',e=>{
    if(e.pointerType!=='mouse'||!motionEnabled()||reduced.matches)return;
    artPointer=(e.clientX/Math.max(innerWidth,1)-.5)*14;schedulePainting();
  },{passive:true});
  function categorySelection(){
    document.querySelectorAll('.blog-nav nav a').forEach(a=>{
      if(a.hash===location.hash)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current');
    });
  }
  addEventListener('hashchange',categorySelection);
  categorySelection();schedulePainting();
