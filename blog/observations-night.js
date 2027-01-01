/* A living rainy city, private to the Observations room. No network or storage. */
(() => {
  'use strict';
  const body=document.body, canvas=document.querySelector('.observation-rain'), button=document.querySelector('#observation-motion');
  if(!body.classList.contains('observation-room')||!canvas||!button)return;
  const ctx=canvas.getContext('2d'), reduced=matchMedia('(prefers-reduced-motion: reduce)');
  if(!ctx)return;
  const filter=document.querySelector('.observation-filters');
  if(filter)filter.open=new URLSearchParams(location.search).size>0;
  let paused=reduced.matches,frame=0,last=0,time=0,w=0,h=0,flashes=[];
  const drops=Array.from({length:86},(_,i)=>({x:(i*.6180339887)%1,y:(i*.754877666)%1,v:52+(i%11)*7,l:16+(i%8)*4,alpha:.20+(i%7)*.035}));
  const light=(x,y,rx,ry,alpha,rgb)=>{
    ctx.save();ctx.translate(x,y);ctx.scale(rx,ry);
    const g=ctx.createRadialGradient(0,0,0,0,0,1);
    g.addColorStop(0,'rgba('+rgb+','+alpha+')');g.addColorStop(.48,'rgba('+rgb+','+alpha*.55+')');g.addColorStop(1,'rgba('+rgb+',0)');
    ctx.fillStyle=g;ctx.fillRect(-1,-1,2,2);ctx.restore();
  };
  function draw() {
    ctx.clearRect(0,0,w,h);const t=time;
    // Project exact positions of the painted windows, lamp and wet street into
    // the fixed cover-cropped art; no glow is placed arbitrarily over text.
    const scale=Math.max(w/1672,h/941),aw=1672*scale,ah=941*scale,ox=(w-aw)*(w<=760?.82:.65),oy=(h-ah)*.5;
    const at=(x,y,rx,ry,a,c)=>light(ox+aw*x,oy+ah*y,aw*rx,ah*ry,a,c);
    // A slow, nonuniform rhythm of different inhabited windows; the lamp
    // and its reflection breathe together rather than flickering in unison.
    const pulse=(speed,phase)=>Math.pow(.5+.5*Math.sin(t*speed+phase+.23*Math.sin(t*.37+phase)),1.5);
    const lamp=pulse(1.12,.65),home=pulse(.89,1.5),desk=pulse(1.03,3.4),room=pulse(.78,4.2);
    at(.945,.105,.055,.072,.07+.48*home,'250,190,102');
    at(.800,.329,.064,.086,.08+.43*desk,'247,177,106');
    at(.945,.688,.059,.077,.06+.38*room,'241,165,96');
    at(.815,.600,.045,.064,.09+.35*pulse(.91,2.1),'242,168,88');
    at(.655,.571,.055,.103,.13+.43*lamp,'255,188,91');
    at(.59,.845,.035,.18,.12+.40*lamp,'248,180,84');
    at(.687,.910,.042,.14,.09+.36*pulse(1.18,3.2),'255,200,110');
    // The actual wet asphalt and sidewalk: broad ripples in the gold
    // reflected lamp columns, moving down the street and fading at their edges.
    for(let i=0;i<16;i++){
      const cycle=(i/16+t*(.075+(i%3)*.013))%1;
      const x=(i%2?.59:.684)+.016*Math.sin(i*2.1+t*.6),y=.72+cycle*.27;
      const width=.010+.022*cycle;
      const alpha=(.06+.23*lamp)*Math.sin(Math.PI*cycle)*(i%3===0?.6:1);
      at(x,y,width,.004+cycle*.009,alpha,'252,189,96');
    }
    // A few real lamplit rain streaks with their own warm glints; ordinary
    // rain remains cool, sparse and less visible across the central text.
    for(const p of drops){
      const x=((p.x*w-t*p.v*.21)%w+w)%w,y=((p.y*h+t*p.v)%h+h)%h;
      const artX=(x-ox)/aw,artY=(y-oy)/ah;
      const caught=(Math.abs(artX-.655)<.105&&artY>.42&&artY<.79);
      const fade=1-.53*Math.exp(-(((x/w-.5)*4.5)**2));
      ctx.lineWidth=caught?1.4:1;
      ctx.strokeStyle=caught?'rgba(255,211,144,'+(p.alpha*(1+.4*lamp))+')':'rgba(189,213,255,'+p.alpha*fade+')';
      ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(x-p.l*.23,y+p.l);ctx.stroke();
    }
    flashes=flashes.filter(p=>t-p.t<1);
    for(const p of flashes){const age=t-p.t,a=Math.max(0,1-age);light(p.x,p.y,19+age*22,12+age*12,a*.43,'241,197,141')}
  }
  function resize(){w=innerWidth;h=innerHeight;const d=Math.min(devicePixelRatio||1,2);canvas.width=Math.round(w*d);canvas.height=Math.round(h*d);ctx.setTransform(d,0,0,d,0,0);draw()}
  function tick(ts){if(paused||document.hidden)return;if(!last)last=ts;const dt=Math.min(90,ts-last)/1000;if(dt>=.03){last=ts;time+=dt;draw()}frame=requestAnimationFrame(tick)}
  function label(){
    const zh=document.documentElement.lang.startsWith('zh');
    button.setAttribute('aria-pressed',String(paused));
    button.setAttribute('aria-label',paused?(zh?'继续背景动画':'Resume atmosphere'):(zh?'暂停背景动画':'Pause atmosphere'));
    button.querySelector('path').setAttribute('d',paused?'M8 5l12 7-12 7z':'M9 5v14M15 5v14');
    body.dataset.observationPaused=String(paused);
  }
  function motion(){label();cancelAnimationFrame(frame);last=0;if(!paused&&!document.hidden)frame=requestAnimationFrame(tick)}
  button.addEventListener('click',()=>{paused=!paused;motion()});
  reduced.addEventListener('change',e=>{paused=e.matches;motion()});
  document.addEventListener('visibilitychange',motion);
  new MutationObserver(label).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
  document.addEventListener('pointerdown',e=>{if(!paused&&!e.target.closest('a,button,input,textarea,select,summary,details,dialog'))flashes.push({x:e.clientX,y:e.clientY,t:time})});
  addEventListener('resize',resize,{passive:true});resize();motion();
})();
