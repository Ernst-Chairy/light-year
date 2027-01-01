  // The same painted sky moves slowly beneath these rooms. Shape the silver
  // trail around actual markers so any future scene count remains coherent.
  const backdrop=document.querySelector('#night-backdrop');
  const painting=backdrop?.querySelector('img');
  const scenes=document.querySelector('.walk-scenes');
  const trail=document.querySelector('.walk-trail');
  const track=trail?.querySelector('path');
  let frame=0,artPointer=0;
  const fine=matchMedia('(pointer: fine)');
  function arrangeTrail(){
    if(!scenes||!trail||!track)return;
    const rect=scenes.getBoundingClientRect();
    const points=[...scenes.querySelectorAll('.walk-node')].map(n=>{
      const r=n.getBoundingClientRect();
      return [r.x+r.width/2-rect.x,r.y+r.height/2-rect.y];
    });
    if(!points.length)return;
    trail.setAttribute('viewBox',`0 0 ${rect.width} ${rect.height}`);
    const begin=[points[0][0],0],end=[points.at(-1)[0],rect.height];
    const route=[begin,...points,end];let d=`M ${begin.join(' ')}`;
    for(let i=1;i<route.length;i++){
      const [x,y]=route[i], [px,py]=route[i-1],dy=(y-py)*.55;
      const sweep=innerWidth>720?Math.min(37,rect.width*.027)*(i%2?1:-1):0;
      d+=` C ${px+sweep} ${py+dy*.56}, ${x-sweep} ${y-dy*.56}, ${x} ${y}`;
    }
    track.setAttribute('d',d);
    scenes.dataset.trailNodes=String(points.length);
  }
  function positionPainting(){
    frame=0;
    if(!backdrop||!painting||!painting.complete||!painting.naturalHeight)return;
    const enabled=motionEnabled()&&!reduced.matches;
    const extent=Math.max(1,document.documentElement.scrollHeight-innerHeight);
    const progress=Math.max(0,Math.min(1,scrollY/extent));
    const distance=Math.max(0,painting.offsetHeight-innerHeight);
    // Landscape stays centred on its composition, with at most 32px
    // of scroll movement. Portrait retains the full painted journey.
    const wide=matchMedia('(orientation: landscape)').matches;
    const travel=wide?Math.min(32,distance):distance;
    const offset=wide?-(distance-travel)/2:0;
    const position=wide&&!enabled? -distance/2 : offset-travel*(enabled?progress:0);
    backdrop.style.setProperty('--art-y',position.toFixed(2)+'px');
    backdrop.style.setProperty('--art-x',(enabled&&fine.matches?artPointer:0).toFixed(2)+'px');
    backdrop.dataset.progress=(enabled?progress:0).toFixed(3);
  }
  function schedulePainting(){if(!frame)frame=requestAnimationFrame(positionPainting);}
  addEventListener('scroll',schedulePainting,{passive:true});
  addEventListener('resize',()=>{arrangeTrail();schedulePainting();},{passive:true});
  painting?.addEventListener('load',schedulePainting);
  document.addEventListener('starlightchange',schedulePainting);
  reduced.addEventListener('change',schedulePainting);
  document.fonts?.ready.then(()=>{arrangeTrail();schedulePainting();});
  if(scenes&&'ResizeObserver' in window)new ResizeObserver(arrangeTrail).observe(scenes);
  document.addEventListener('pointermove',e=>{
    if(e.pointerType!=='mouse'||!motionEnabled()||reduced.matches)return;
    artPointer=(e.clientX/Math.max(innerWidth,1)-.5)*14;schedulePainting();
    scenes?.querySelectorAll('.walk-scene').forEach(scene=>{
      const r=scene.querySelector('.walk-node').getBoundingClientRect();
      scene.classList.toggle('near-star',Math.hypot(e.clientX-r.x-r.width/2,e.clientY-r.y-r.height/2)<100);
    });
  },{passive:true});
  document.addEventListener('starlightchange',()=>{if(!motionEnabled())scenes?.querySelectorAll('.near-star').forEach(n=>n.classList.remove('near-star'));});
  if('IntersectionObserver' in window){
    const observer=new IntersectionObserver(entries=>entries.forEach(entry=>{
      if(entry.isIntersecting){if(motionEnabled()&&!reduced.matches)entry.target.classList.add('arrived');observer.unobserve(entry.target);}
    }),{threshold:.15});
    scenes?.querySelectorAll('.walk-scene').forEach(el=>observer.observe(el));
  }
  arrangeTrail();schedulePainting();
