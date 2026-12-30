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
    backdrop.style.setProperty('--art-y',(-distance*(moving?progress:0)).toFixed(2)+'px');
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
  let targetX=0,targetY=0,driftX=0,driftY=0,depthScroll=0,flare=null;
  let meteor=null,nextMeteor=720,meteorCount=0;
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
    const count=Math.min(110,Math.max(40,Math.round(width*height/11000)));
    stars=Array.from({length:count},(_,i)=>{
      const depth=.32+rand()*.68;
      let x=rand();
      if (i%4===0) x=rand()*.19;
      if (i%4===1) x=1-rand()*.19;
      const y=rand()*height;
      return{x:x*width,y,depth,r:.34+depth*.82,phase:rand()*Math.PI*2,base:.16+rand()*.31,glint:i%13===0,warm:i%9===0};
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
    meteor={x,y,vx,vy,born:elapsed,duration:1250+showerRandom()*460,length:Math.min(width,height)*( .17+showerRandom()*.1)};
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
      nextMeteor=elapsed+1700+showerRandom()*2400;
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
    ctx.globalAlpha=alpha*.4;ctx.strokeStyle=glow;ctx.lineWidth=4;
    ctx.beginPath();ctx.moveTo(tx,ty);ctx.lineTo(x,y);ctx.stroke();
    ctx.globalAlpha=alpha;ctx.lineWidth=1.45;
    ctx.beginPath();ctx.moveTo(tx,ty);ctx.lineTo(x,y);ctx.stroke();
    ctx.fillStyle='#fdf4df';ctx.beginPath();ctx.arc(x,y,1.35,0,Math.PI*2);ctx.fill();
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
      const wave=moving ? .57+.43*Math.sin(elapsed/1500+s.phase) : .65;
      const opacity=Math.max(.08,s.base+.31*wave);
      ctx.globalAlpha=opacity;
      ctx.fillStyle=s.warm?'#f0dbb5':'#c3d7ff';
      ctx.beginPath();ctx.arc(px,py,s.r,0,Math.PI*2);ctx.fill();
      if (s.glint) {
        ctx.globalAlpha=opacity*.3;
        ctx.fillRect(px-3.4,py-.32,6.8,.64);ctx.fillRect(px-.32,py-3.4,.64,6.8);
      }
    }
    if(moving)drawMeteor();
    if (moving && flare) {
      const age=now-flare.start;
      if(age<720) {
        const t=age/720,r=14+55*t;
        ctx.globalAlpha=(1-t)*.32;
        ctx.strokeStyle='#d4e0fe';ctx.lineWidth=.6;
        ctx.beginPath();ctx.arc(flare.x,flare.y,r,0,Math.PI*2);ctx.stroke();
      } else flare=null;
    }
    ctx.globalAlpha=1;
  }
  function tick(now) {
    raf=0;
    if(!motionEnabled()||document.hidden) return;
    paint(now); raf=requestAnimationFrame(tick);
  }
  function restart() {
    if (raf) cancelAnimationFrame(raf);
    if(!motionEnabled()){meteor=null;nextMeteor=elapsed+720;canvas.dataset.meteorActive='false';}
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
  document.addEventListener('pointerdown',e=>{
    if(!motionEnabled()||!e.target.closest || e.target.closest('a,button,input,dialog,header,.hero'))return;
    if(e.clientY+window.scrollY<hero.clientHeight)return;
    flare={x:e.clientX,y:e.clientY,start:performance.now()};
  },{passive:true});
  size();restart();
})();
