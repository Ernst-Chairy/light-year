/* The illustrated Chronicle breathes behind a stable folio.
   All positions below correspond to features in the two commissioned paintings.
   No external requests, no storage, no modification of the article itself. */
(() => {
  'use strict';
  const body=document.body, art=document.querySelector('.folio-night-art'), canvas=document.querySelector('.folio-moving-light'), btn=document.querySelector('#folio-motion');
  if(!body.classList.contains('fusheng-room')||!art||!canvas||!btn)return;
  const ctx=canvas.getContext('2d'), reduce=matchMedia('(prefers-reduced-motion: reduce)');
  if(!ctx)return;
  let paused=reduce.matches, frame=0, last=0, t=0, w=0,h=0, viewport=null, flashes=[];
  const portrait={
    moon:[.879,.102],lamps:[[.121,.472,.06,.105],[.164,.686,.018,.028],[.273,.716,.015,.018],[.55,.725,.014,.025]],
    water:{x:.75,y:.84,rx:.23,ry:.10,reflectionX:.74,from:.755,to:.92,patches:[[.72,.83,.24,.11],[.85,.88,.12,.06]]},
    papers:[[.24,.19],[.37,.47],[.23,.57],[.55,.83],[.60,.86]], clouds:[[.80,.145,.13,.05],[.76,.57,.25,.05]]
  };
  // This composition is separately painted, not a resized portrait.
  const landscape={
    moon:[.758,.122],lamps:[[.802,.768,.036,.06],[.892,.571,.023,.04],[.935,.555,.025,.057],[.652,.513,.018,.022],[.789,.521,.021,.03]],
    water:{x:.685,y:.78,rx:.19,ry:.15,reflectionX:.676,from:.590,to:.93,patches:[[.675,.73,.18,.16],[.795,.86,.095,.055]]},
    papers:[[.95,.15],[.91,.26],[.85,.34]], clouds:[[.73,.175,.18,.062],[.58,.405,.24,.058]]
  };
  function position(){
    if(!art.naturalWidth)return;
    const portraitArt=art.naturalHeight>art.naturalWidth,scale=Math.max(w/art.naturalWidth,h/art.naturalHeight),aw=art.naturalWidth*scale,ah=art.naturalHeight*scale;
    const pos=getComputedStyle(art).objectPosition.split(' ').map(s=>parseFloat(s)/100);
    viewport={isPortrait:portraitArt,scene:portraitArt?portrait:landscape,aw,ah,ox:(w-aw)*(Number.isFinite(pos[0])?pos[0]:.5),oy:(h-ah)*(Number.isFinite(pos[1])?pos[1]:.5)};
  }
  function glow(x,y,rx,ry,a,rgb){
    if(rx<=0||ry<=0||a<=0)return;
    ctx.save();ctx.translate(x,y);ctx.scale(rx,ry);
    const g=ctx.createRadialGradient(0,0,0,0,0,1);
    g.addColorStop(0,'rgba('+rgb+','+Math.min(1,a)+')');g.addColorStop(.46,'rgba('+rgb+','+Math.min(1,a*.46)+')');g.addColorStop(1,'rgba('+rgb+',0)');
    ctx.fillStyle=g;ctx.fillRect(-1,-1,2,2);ctx.restore();
  }
  const at=(x,y,rx,ry,a,c)=>{const v=viewport;glow(v.ox+v.aw*x,v.oy+v.ah*y,v.aw*rx,v.ah*ry,a,c)};
  const pulse=(speed,phase)=>.5+.5*Math.sin(t*speed+phase+.23*Math.sin(t*.43+phase));
  // Resample the actual painted water into two small soft-edged patches.
  // Subtle horizontal displacement of the source reflection moves its brushwork,
  // instead of simply animating unrelated particles over a static illustration.
  const patch=document.createElement('canvas'),pc=patch.getContext('2d');
  patch.width=200;patch.height=100;
  function movingWater(q,strength){
    const v=viewport, iw=art.naturalWidth, ih=art.naturalHeight;
    if(!pc||!iw||!ih)return;
    for(const r of q.patches){
      const [x,y,rx,ry]=r,sx=(x-rx)*iw,sy=(y-ry)*ih,sw=2*rx*iw,sh=2*ry*ih;
      pc.clearRect(0,0,200,100);pc.globalCompositeOperation='source-over';
      for(let row=0;row<100;row+=2){
        const shift=5.2*Math.sin(t*1.65+row*.29)+2.5*Math.sin(t*.86-row*.39);
        pc.drawImage(art,sx,sy+sh*row/100,sw,sh*.02,shift,row,200,2);
      }
      pc.globalCompositeOperation='destination-in';
      // Elliptical mask, transformed relative to the patch.
      pc.save();pc.translate(100,50);pc.scale(100,50);
      const edge=pc.createRadialGradient(0,0,0,0,0,1);
      edge.addColorStop(0,'rgba(0,0,0,.85)');edge.addColorStop(.55,'rgba(0,0,0,.78)');edge.addColorStop(1,'rgba(0,0,0,0)');
      pc.fillStyle=edge;pc.fillRect(-1,-1,2,2);pc.restore();
      pc.globalCompositeOperation='source-over';
      ctx.save();ctx.globalAlpha=.92*strength;ctx.drawImage(patch,v.ox+v.aw*(x-rx),v.oy+v.ah*(y-ry),v.aw*2*rx,v.ah*2*ry);ctx.restore();
    }
  }
  function draw(){
    ctx.clearRect(0,0,w,h);
    if(!viewport)return;
    const v=viewport,s=v.scene,reading=!!body.querySelector('.journal-article'),strength=reading?.84:1;
    // Lanterns breathe independently. The light already painted around the
    // original source is intensified rather than covered by an opaque shape.
    s.lamps.forEach((p,i)=>at(...p,(.10+.34*pulse(1.45-i*.17,i*1.8))*strength,'255,203,126'));
    at(s.moon[0],s.moon[1],.045,.045,(.07+.13*pulse(.43,1))*strength,'224,227,248');
    // Wash moving over painted cloud/river regions; no blur or whole-image pan.
    for(const [i,c] of s.clouds.entries()){
      at(c[0]+.031*Math.sin(t*.33+i),c[1]+.008*Math.cos(t*.24+i),c[2],c[3],(.025+.047*pulse(.52,i))*strength,'158,176,215');
    }
    // Moon in the river, fragmented into horizontal moving ripples. Their
    // geometry is confined to the painted water and follows its perspective.
    const q=s.water;
    movingWater(q,strength);
    at(q.x,q.y,q.rx,q.ry,(.06+.24*pulse(.76,.5))*strength,'214,188,148');
    for(let i=0;i<23;i++){
      const f=(i/23+t*(.060+(i%4)*.008))%1;
      const y=q.from+(q.to-q.from)*f,x=q.reflectionX+.045*Math.sin(i*1.7+t*.62);
      const a=(.11+.44*pulse(.95,i*.8))*Math.sin(Math.PI*f)*strength;
      at(x,y,.010+.035*f,.0015+.0015*f,a,'245,211,161');
    }
    // Several small paper petals drift in the clear painted air, never over
    // an interactive element (the entire stage is pointer-inert).
    for(const [i,p] of s.papers.entries()){
      const phase=t*(.16+i*.021)+i*1.71;
      const x=v.ox+v.aw*(p[0]+Math.sin(phase)*.055),y=v.oy+v.ah*(p[1]+Math.sin(phase*.83+i)*.033);
      const size=Math.min(14,Math.max(5,v.aw*.010));
      ctx.save();ctx.translate(x,y);ctx.rotate(Math.sin(phase*1.3)*.65+.3);
      ctx.beginPath();ctx.moveTo(-size*.55,-size*.18);ctx.quadraticCurveTo(-size*.1,-size*.38,size*.58,-size*.11);ctx.lineTo(size*.25,size*.23);ctx.quadraticCurveTo(-size*.24,size*.38,-size*.55,-size*.18);
      ctx.fillStyle='rgba(240,213,173,'+(.26+.34*pulse(.48,i))*strength+')';ctx.fill();ctx.restore();
    }
    // A few visible stars in clear sky (always outside the reading controls).
    for(let i=0;i<13;i++){
      const x=(i*.61803398875+.08)%1,y=((i*.38196601125)%1)*.29+.025;
      at(x,y,.0034,.0028,(.12+.40*pulse(1.08,i*2.4))*strength,'239,224,198');
    }
    flashes=flashes.filter(p=>t-p.t<1.4);
    for(const p of flashes){
      const age=t-p.t,a=(1-age/1.4)**2;
      glow(p.x,p.y,14+age*39,14+age*39,a*.46,'242,211,163');
      ctx.strokeStyle='rgba(242,216,169,'+(a*.67)+')';ctx.lineWidth=1;
      ctx.beginPath();ctx.moveTo(p.x-11*a,p.y);ctx.lineTo(p.x+11*a,p.y);ctx.moveTo(p.x,p.y-11*a);ctx.lineTo(p.x,p.y+11*a);ctx.stroke();
    }
  }
  function resize(){
    w=innerWidth;h=innerHeight;const d=Math.min(devicePixelRatio||1,2);canvas.width=Math.round(w*d);canvas.height=Math.round(h*d);ctx.setTransform(d,0,0,d,0,0);position();draw();
  }
  function tick(ts){
    if(paused||document.hidden)return;
    if(!last)last=ts;
    const dt=Math.min(90,ts-last)/1000;
    if(dt>=.034){last=ts;t+=dt;draw()}
    frame=requestAnimationFrame(tick);
  }
  function label(){
    const zh=document.documentElement.lang.startsWith('zh');
    btn.setAttribute('aria-pressed',String(paused));
    btn.setAttribute('aria-label',paused?(zh?'继续背景动画':'Resume atmosphere'):(zh?'暂停背景动画':'Pause atmosphere'));
    btn.querySelector('path').setAttribute('d',paused?'M8 5l12 7-12 7z':'M9 5v14M15 5v14');
    body.dataset.folioPaused=String(paused);
  }
  function motion(){label();cancelAnimationFrame(frame);last=0;if(!paused&&!document.hidden)frame=requestAnimationFrame(tick)}
  btn.addEventListener('click',()=>{paused=!paused;motion()});
  reduce.addEventListener('change',e=>{paused=e.matches;motion()});
  document.addEventListener('visibilitychange',motion);
  new MutationObserver(label).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
  document.addEventListener('pointerdown',e=>{if(!paused&&!e.target.closest('a,button,input,textarea,select,summary,details,dialog'))flashes.push({x:e.clientX,y:e.clientY,t})});
  addEventListener('resize',resize,{passive:true});
  art.addEventListener('load',resize);
  resize();motion();
})();
