/* The homepage instrument is an illustration, not a new ephemeris. */
(() => {
  'use strict';
  const slider = document.querySelector('#orbit-time');
  const output = document.querySelector('#orbit-day');
  const play = document.querySelector('#orbit-play');
  const playText = document.querySelector('#orbit-play-text');
  const dots = [...document.querySelectorAll('[data-orbit-point]')];
  const radii = [[18,10],[29,16],[42,23],[56,31],[78,43],[101,56],[126,69],[151,83]];
  const periods = [87.97,224.7,365.25,686.98,4332.59,10759,30688.5,60182];
  const phases = [.71,2.24,3.9,5.22,1.26,4.5,2.78,5.82];
  const key = 'light-year.home.orbit-offset-v1';
  if (slider && output && dots.length === 8) {
    try {
      const saved = localStorage.getItem(key);
      if (saved !== null && /^-?\d+$/.test(saved))
        slider.value = String(Math.max(-180,Math.min(180,Number(saved))));
    } catch {}
    const render = () => {
      const day = Number(slider.value);
      dots.forEach((dot,i) => {
        const angle = phases[i]+day*2*Math.PI/periods[i];
        dot.setAttribute('cx',(180+radii[i][0]*Math.cos(angle)).toFixed(2));
        dot.setAttribute('cy',(98+radii[i][1]*Math.sin(angle)).toFixed(2));
      });
      const value = day > 0 ? '+'+day : day < 0 ? '−'+Math.abs(day) : '0';
      const chinese = document.documentElement.lang.startsWith('zh');
      output.value = value+(chinese?' 天':' d');
      slider.setAttribute('aria-valuetext',value+(chinese?' 天':' days'));
    };
    slider.disabled = false;
    let timer = 0;
    const setPlayLabel = () => {
      const active = Boolean(timer);
      if (!play || !playText) return;
      play.setAttribute('aria-pressed',String(active));
      play.querySelector('.play-symbol').textContent = active ? 'Ⅱ' : '▶';
      playText.textContent = document.documentElement.lang.startsWith('zh')
        ? (active?'暂停时间':'让时间流动') : (active?'Pause time':'Play time');
    };
    const stop = () => { if (timer) clearInterval(timer); timer = 0; setPlayLabel(); };
    if (play) {
      play.disabled = false;
      play.addEventListener('click',() => {
        if (timer) { stop(); return; }
        timer = setInterval(() => {
          const day = Number(slider.value);
          slider.value = String(day >= 180 ? -180 : day + 1);
          render();
        }, 100);
        setPlayLabel();
      });
      document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();});
    }
    slider.addEventListener('input', () => {
      stop();
      render();
      try { localStorage.setItem(key,slider.value); } catch {}
    });
    document.addEventListener('lylanguage',()=>{render();setPlayLabel();});
    render();
  }
  const hero = document.querySelector('.hero');
  if (!hero) return;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const switcher = document.querySelector('#starlight-switch');
  let explicit = null;
  try {
    const remembered = localStorage.getItem('light-year.home.starlight-v1');
    if (remembered === 'on' || remembered === 'off') explicit = remembered === 'on';
  } catch {}
  const motionEnabled = () => explicit === null ? !reduced.matches : explicit;
  const syncMotion = () => {
    document.body.dataset.starlight = motionEnabled() ? 'on' : 'off';
    if (switcher) switcher.setAttribute('aria-pressed',String(motionEnabled()));
    document.dispatchEvent(new Event('starlightchange'));
  };
  if (switcher) {
    switcher.hidden = false;
    switcher.addEventListener('click', () => {
      explicit = !motionEnabled();
      try { localStorage.setItem('light-year.home.starlight-v1',explicit?'on':'off'); } catch {}
      syncMotion();
    });
  }
  reduced.addEventListener('change', syncMotion);
  syncMotion();
  const fine = matchMedia('(pointer: fine)');
  let frame = 0,x = 0,y = 0,artPointer = 0;
  const backdrop=document.querySelector('#night-backdrop');
  const painting=backdrop?.querySelector('img');
  // Move a genuine painted night-sky scroll behind the foreground. Preserve
  // the original aspect ratio, and map the page journey to the available image.
  function positionPainting() {
    if(!backdrop||!painting||!painting.complete||!painting.naturalHeight)return;
    const moving=motionEnabled()&&!reduced.matches;
    const start=hero.offsetHeight*.75;
    const extent=Math.max(1,document.documentElement.scrollHeight-innerHeight-start);
    const progress=Math.max(0,Math.min(1,(scrollY-start)/extent));
    const distance=Math.max(0,painting.offsetHeight-innerHeight);
    // Landscape stays centred on its composition, with at most 32px
    // of scroll movement. Portrait retains the full painted journey.
    const wide=matchMedia('(orientation: landscape)').matches;
    const travel=wide?Math.min(32,distance):distance;
    const offset=wide?-(distance-travel)/2:0;
    const position=wide&&!moving? -distance/2 : offset-travel*(moving?progress:0);
    backdrop.style.setProperty('--art-y',position.toFixed(2)+'px');
    backdrop.style.setProperty('--art-x',(moving&&fine.matches?artPointer:0).toFixed(2)+'px');
    backdrop.dataset.progress=(moving?progress:0).toFixed(3);
  }
  const apply = () => {
    frame = 0;
    const enabled = motionEnabled() && !reduced.matches && fine.matches && innerWidth>760;
    const scrolling = motionEnabled() && !reduced.matches;
    hero.style.setProperty('--hero-x',(enabled?x:0)+'px');
    hero.style.setProperty('--hero-y',(enabled?y:0)+'px');
    hero.style.setProperty('--hero-scroll',(scrolling?Math.min(55,Math.max(0,scrollY)*.17):0)+'px');
    hero.style.setProperty('--sky-x',(enabled?-x*.7:0)+'px');
    hero.style.setProperty('--sky-y',(enabled?-y*.7:0)+'px');
    positionPainting();
  };
  const schedule = () => { if (!frame) frame=requestAnimationFrame(apply); };
  hero.addEventListener('pointermove',event => {
    if (event.pointerType !== 'mouse' || !motionEnabled() || reduced.matches) return;
    const bounds = hero.getBoundingClientRect();
    x = ((event.clientX-bounds.left)/bounds.width-.5)*46;
    y = ((event.clientY-bounds.top)/bounds.height-.5)*32;
    schedule();
  },{passive:true});
  hero.addEventListener('pointerleave',()=>{x=0;y=0;schedule();});
  window.addEventListener('scroll',schedule,{passive:true});
  window.addEventListener('resize',schedule,{passive:true});
  painting?.addEventListener('load',schedule);
  document.fonts?.ready.then(schedule);
  document.addEventListener('pointermove',event=>{
    if(event.pointerType!=='mouse'||!motionEnabled()||reduced.matches)return;
    artPointer=(event.clientX/Math.max(1,innerWidth)-.5)*14;schedule();
  },{passive:true});
  schedule();
  reduced.addEventListener('change',schedule);
  document.addEventListener('starlightchange',schedule);
  fine.addEventListener('change',schedule);
  if ('IntersectionObserver' in window && !reduced.matches) {
    const observer = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          if (motionEnabled() && !reduced.matches) entry.target.classList.add('section-arrived');
          observer.unobserve(entry.target);
        }
      });
    },{threshold:.08});
    document.querySelectorAll('main .section').forEach(section=>observer.observe(section));
  }

  // A continuous, independent star layer across the long scroll. No image
  // duplication, external requests, tracking, or interception of touch scroll.
  const canvas = document.querySelector('#night-atmosphere');
  const ctx = canvas?.getContext('2d',{alpha:true});
  if (!ctx) return;
  let width=0,height=0,dpr=1,stars=[],raf=0,last=0,elapsed=0;
  let targetX=0,targetY=0,driftX=0,driftY=0,depthScroll=0;
  let meteor=null,nextMeteor=320,meteorCount=0;
  const showerRandom=random(792346);
  function random(seed) {
    let state=seed>>>0;
    return () => {state=(1664525*state+1013904223)>>>0;return state/4294967296;};
  }
  function size() {
    const box=canvas.getBoundingClientRect();
    width=Math.max(1,box.width);height=Math.max(1,box.height);
    dpr=Math.min(1.6,window.devicePixelRatio||1);
    canvas.width=Math.round(width*dpr);canvas.height=Math.round(height*dpr);
    ctx.setTransform(dpr,0,0,dpr,0,0);
    const rand=random(112928);
    const count=Math.min(150,Math.max(58,Math.round(width*height/8500)));
    stars=Array.from({length:count},(_,i)=>{
      const depth=.32+rand()*.68;
      let x=rand();
      if (i%4===0) x=rand()*.19;
      if (i%4===1) x=1-rand()*.19;
      const y=rand()*height;
      return{x:x*width,y,depth,r:.38+depth*.94,phase:rand()*Math.PI*2,base:.17+rand()*.32,glint:i%10===0,warm:i%9===0};
    });
    paint(performance.now(),true);
  }
  function wrap(v,n) {return (v%n+n)%n;}
  function beginMeteor() {
    const direction=showerRandom()<.78?-1:1;
    const x=width*(direction<0?.69+showerRandom()*.28:.06+showerRandom()*.2);
    const y=height*(.06+showerRandom()*.28);
    const speed=Math.max(245,Math.min(660,width*(.38+showerRandom()*.21)));
    const vx=direction*speed,vy=speed*(.46+showerRandom()*.22);
    meteor={x,y,vx,vy,born:elapsed,duration:1400+showerRandom()*400,length:Math.min(width,height)*( .17+showerRandom()*.1)};
    meteorCount++;
    canvas.dataset.meteorCount=String(meteorCount);
    canvas.dataset.meteorActive='true';
  }
  function drawMeteor() {
    if (!meteor && elapsed>=nextMeteor) beginMeteor();
    if (!meteor) return;
    const age=elapsed-meteor.born;
    if(age>=meteor.duration) {
      meteor=null;canvas.dataset.meteorActive='false';
      nextMeteor=elapsed+600+showerRandom()*1250;
      return;
    }
    const x=meteor.x+meteor.vx*age/1000,y=meteor.y+meteor.vy*age/1000;
    const speed=Math.hypot(meteor.vx,meteor.vy),ux=meteor.vx/speed,uy=meteor.vy/speed;
    const tx=x-ux*meteor.length,ty=y-uy*meteor.length;
    const glow=ctx.createLinearGradient(tx,ty,x,y);
    glow.addColorStop(0,'rgba(129,169,255,0)');
    glow.addColorStop(.45,'rgba(158,187,255,.22)');
    glow.addColorStop(.85,'rgba(203,221,255,.68)');
    glow.addColorStop(1,'rgba(252,242,224,.98)');
    const alpha=Math.max(0,Math.min(1,age/125,(meteor.duration-age)/330));
    ctx.globalAlpha=alpha*.48;ctx.strokeStyle=glow;ctx.lineWidth=4.6;
    ctx.beginPath();ctx.moveTo(tx,ty);ctx.lineTo(x,y);ctx.stroke();
    ctx.globalAlpha=alpha;ctx.lineWidth=1.8;
    ctx.beginPath();ctx.moveTo(tx,ty);ctx.lineTo(x,y);ctx.stroke();
    ctx.fillStyle='#fdf4df';ctx.beginPath();ctx.arc(x,y,1.6,0,Math.PI*2);ctx.fill();
    // Occasional companion streak, a little behind the main meteor.
    if(meteorCount%3===0 && age>180 && age<meteor.duration-80){
      const sx=x-meteor.vx*.23,sy=y-meteor.vy*.23-24;
      const ex=sx-ux*meteor.length*.58,ey=sy-uy*meteor.length*.58;
      const companion=ctx.createLinearGradient(ex,ey,sx,sy);
      companion.addColorStop(0,'rgba(154,187,255,0)');
      companion.addColorStop(1,'rgba(226,234,255,.76)');
      ctx.globalAlpha=alpha*.64;ctx.strokeStyle=companion;ctx.lineWidth=1.1;
      ctx.beginPath();ctx.moveTo(ex,ey);ctx.lineTo(sx,sy);ctx.stroke();
    }
  }
  function paint(now,force=false) {
    if (!force && now-last<32) return;
    const dt=Math.min(70,Math.max(0,now-last)||16);
    last=now;
    const moving=motionEnabled()&&!document.hidden;
    if (moving) {
      elapsed+=dt;
      driftX+=(targetX-driftX)*.09;
      driftY+=(targetY-driftY)*.09;
      depthScroll+=(window.scrollY-depthScroll)*.16;
    }
    ctx.clearRect(0,0,width,height);
    for(const s of stars) {
      const px=wrap(s.x+(moving?driftX*s.depth+Math.sin(elapsed/7200+s.phase)*9*s.depth:0),width);
      const py=wrap(s.y-(moving?depthScroll*.17*s.depth+driftY*s.depth+elapsed*.004*s.depth:0),height);
      const wave=moving ? .57+.43*Math.sin(elapsed/740+s.phase) : .65;
      const opacity=Math.max(.08,s.base+.43*wave);
      ctx.globalAlpha=opacity;
      ctx.fillStyle=s.warm?'#f0dbb5':'#c3d7ff';
      ctx.beginPath();ctx.arc(px,py,s.r,0,Math.PI*2);ctx.fill();
      if (s.glint) {
        ctx.globalAlpha=opacity*.51;
        ctx.fillRect(px-3.4,py-.32,6.8,.64);ctx.fillRect(px-.32,py-3.4,.64,6.8);
      }
    }
    if(moving)drawMeteor();
    ctx.globalAlpha=1;
  }
  function tick(now) {
    raf=0;
    if(!motionEnabled()||document.hidden) return;
    paint(now); raf=requestAnimationFrame(tick);
  }
  function restart() {
    if (raf) cancelAnimationFrame(raf);
    if(!motionEnabled()){meteor=null;nextMeteor=elapsed+320;canvas.dataset.meteorActive='false';}
    raf=0; last=performance.now();paint(last,true);
    if (motionEnabled()&&!document.hidden) raf=requestAnimationFrame(tick);
  }
  window.addEventListener('resize',size,{passive:true});
  document.addEventListener('visibilitychange',restart);
  document.addEventListener('starlightchange',restart);
  document.addEventListener('pointermove',e=>{
    if(!motionEnabled()||e.pointerType!=='mouse')return;
    targetX=(e.clientX/Math.max(width,1)-.5)*58;
    targetY=(e.clientY/Math.max(height,1)-.5)*38;
  },{passive:true});
  // A separate foreground response, visible even over the original hero.
  // It is decorative, never intercepts clicks, and never triggers on scrolling,
  // a long press, or on links and other interactive controls.
  let press=null,responseCount=0;
  const avoid='a,button,input,select,textarea,dialog,header,[contenteditable],[role="button"]';
  function clearResponses(){document.querySelectorAll('.pointer-starlight').forEach(el=>el.remove());}
  function responsesAllowed(){return motionEnabled()&&!reduced.matches&&!document.hidden;}
  function showResponse(x,y){
    if(!responsesAllowed())return;
    responseCount++;
    const existing=[...document.querySelectorAll('.pointer-starlight')];
    while(existing.length>=3)existing.shift().remove();
    const pulse=document.createElement('span');
    pulse.className='pointer-starlight';
    pulse.setAttribute('aria-hidden','true');
    pulse.style.setProperty('--spark-x',x+'px');pulse.style.setProperty('--spark-y',y+'px');
    if(responseCount%3===0){
      pulse.classList.add('with-meteor');
      pulse.append(document.createElement('i'));
    }
    document.body.append(pulse);
    canvas.dataset.responseCount=String(responseCount);
    pulse.addEventListener('animationend',event=>{if(event.target===pulse&&event.animationName==='pointer-star')pulse.remove();});
    setTimeout(()=>pulse.remove(),1300);
  }
  document.addEventListener('pointerdown',e=>{
    if(!responsesAllowed()||!e.isPrimary||e.button!==0||!e.target.closest||e.target.closest(avoid))return;
    press={id:e.pointerId,x:e.clientX,y:e.clientY,at:performance.now()};
  },{passive:true});
  document.addEventListener('pointerup',e=>{
    if(!press||e.pointerId!==press.id)return;
    const start=press;press=null;
    if(!responsesAllowed()||!e.target.closest||e.target.closest(avoid)||
       performance.now()-start.at>450||Math.hypot(e.clientX-start.x,e.clientY-start.y)>12)return;
    showResponse(e.clientX,e.clientY);
  },{passive:true});
  document.addEventListener('pointercancel',()=>{press=null;},{passive:true});
  document.addEventListener('starlightchange',()=>{if(!responsesAllowed())clearResponses();});
  reduced.addEventListener('change',()=>{if(!responsesAllowed())clearResponses();});
  document.addEventListener('visibilitychange',()=>{if(document.hidden)clearResponses();});
  size();restart();
})();
