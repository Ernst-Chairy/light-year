(() => {
  'use strict';
  const {$,t}=LY, O=Orbit, body=document.body;
  const control=$('#motion-control'), menu=$('#menu-toggle'), header=$('#masthead');
  const motion=$('#postoffice-motion'), ctx=motion.getContext('2d'), reduced=matchMedia('(prefers-reduced-motion: reduce)');
  const to=$('#to'), date=$('#date'), paper=$('#paper'), envelope=$('#open-letter');
  const chart=$('#route-chart'), orbits=$('#route-orbits'), route=$('#mail-route');
  const marker=$('#earth-location'), courier=$('#mail-courier'), buttons=$('#orbit-destinations');
  const status=$('#delivery-status'), download=$('#download'), ns='http://www.w3.org/2000/svg';
  const ids=['sun','0','1','3','4','5','6','7'], radii=[34,61,88,116,146,179,214,246];
  let paused=reduced.matches, frame=0, last=0, elapsed=0, w=0,h=0, sparks=[], delivery=0, running=false, sealed=false;
  let routeLength=0, currentDay='', currentPlanet='', positions={};
  const point=(tag,props)=>{const node=document.createElementNS(ns,tag);for(const [k,v] of Object.entries(props))node.setAttribute(k,v);return node};
  const trail=point('path',{id:'mail-trail',pathLength:100,'aria-hidden':'true'});
  const arrival=point('circle',{id:'mail-arrival',r:9,'aria-hidden':'true'});
  chart.insertBefore(trail,marker);chart.insertBefore(arrival,courier);
  const name=value=>value==='sun'?['太阳','Sun']:O.names[Number(value)];
  const planets=ids.map(value=>{
    const b=document.createElement('button');b.type='button';b.dataset.planet=value;
    b.style.setProperty('--planet',value==='sun'?'#f1ce80':O.colors[Number(value)]);
    b.innerHTML='<i aria-hidden="true"></i><span></span>';
    b.addEventListener('click',()=>{to.value=value;to.dispatchEvent(new Event('change',{bubbles:true}));openLetter()});
    buttons.append(b);return b;
  });
  for(const r of radii)orbits.append(point('ellipse',{cx:300,cy:160,rx:r,ry:r*.46}));
  // Actual dated longitude, with deliberately spaced schematic orbit radii.
  function orbitPoint(index,ms){
    const [x,y]=O.elements(index,ms).xyz, a=Math.atan2(y,x),r=radii[index];
    return {x:300+Math.cos(a)*r,y:160+Math.sin(a)*r*.46};
  }
  function statusCopy(){
    status.textContent=sealed
      ? running?t('微光正在沿示意航线远行…','A little light is travelling along the illustrated route…')
        :t('微光抵达 · 这是航线演示，并非真实寄送。','Light has arrived · an illustration, not an actual delivery.')
      :t('盖上邮戳后，微光会沿示意航线抵达你选中的星球。','Stamp the card to watch a light travel to your chosen world.');
  }
  function setCourier(progress){
    if(!routeLength)return;
    const p=route.getPointAtLength(Math.max(0,Math.min(1,progress))*routeLength);
    courier.setAttribute('cx',String(p.x));courier.setAttribute('cy',String(p.y));
    courier.setAttribute('opacity',sealed?'1':'0');
    trail.style.strokeDashoffset=String(100*(1-progress));
    chart.dataset.arrived=String(sealed&&progress===1);
    chart.dataset.deliveryProgress=String(progress===1?1:Math.min(.999,Math.round(progress*1000)/1000));
  }
  function syncChart(){
    const valid=Number.isFinite(O.parse(date.value))?date.value:currentDay||date.value;
    if(!Number.isFinite(O.parse(valid)))return;
    const changed=valid!==currentDay||to.value!==currentPlanet;
    currentDay=valid;currentPlanet=to.value;const ms=O.parse(valid);
    positions={sun:{x:300,y:160},earth:orbitPoint(2,ms)};
    for(let i=0;i<8;i++)positions[String(i)]=orbitPoint(i,ms);
    marker.setAttribute('transform','translate('+positions.earth.x+' '+positions.earth.y+')');
    $('#earth-label').textContent=t('地球','Earth');
    const bounds=buttons.getBoundingClientRect(), placed=[];
    let leaders=chart.querySelector('#orbit-leaders');
    if(!leaders){leaders=point('g',{id:'orbit-leaders'});chart.insertBefore(leaders,route)}
    leaders.replaceChildren();
    for(const b of planets){
      const v=b.dataset.planet,p=positions[v],n=t(...name(v));
      const ox=p.x*bounds.width/600,oy=p.y*bounds.height/320;
      let best={x:ox,y:oy},bestScore=Infinity;
      // Offset overlapping labels/hit areas, with a leader to the real dated point.
      for(const radius of [0,24,40,56,72,88]){
        for(let i=0;i<(radius?16:1);i++){
          const a=i*Math.PI/8, x=Math.min(bounds.width-27,Math.max(27,ox+radius*Math.cos(a))),y=Math.min(bounds.height-25,Math.max(22,oy+radius*Math.sin(a)));
          const d=Math.hypot(x-ox,y-oy),collision=placed.reduce((v,q)=>v+Math.max(0,47-Math.hypot(x-q.x,(y-q.y)*.85))**2,0),score=d+collision*8;
          if(score<bestScore){bestScore=score;best={x,y}}
        }
        if(bestScore<=radius+1)break;
      }
      placed.push(best);
      b.style.left=best.x/bounds.width*100+'%';b.style.top=best.y/bounds.height*100+'%';
      if(Math.hypot(best.x-ox,best.y-oy)>5){
        leaders.append(point('line',{x1:p.x,y1:p.y,x2:best.x*600/bounds.width,y2:best.y*320/bounds.height}));
        leaders.append(point('circle',{cx:p.x,cy:p.y,r:3,class:v===to.value?'chosen':'',fill:v==='sun'?'#f1ce80':O.colors[Number(v)]}));
      }
      b.setAttribute('aria-pressed',String(v===to.value));b.setAttribute('aria-label',t('寄往','Address to ')+n);
      b.querySelector('span').textContent=n;b.title=n;
      b.style.zIndex=v===to.value?'4':v==='sun'?'2':'3';
    }
    $('#route-destination').textContent=t('寄往 · ','To · ')+t(...name(to.value));
    const a=positions.earth,b=positions[to.value],dx=b.x-a.x,dy=b.y-a.y;
    const length=Math.hypot(dx,dy)||1,k=Math.min(52,length*.24);
    const mx=(a.x+b.x)/2-dy/length*k,my=(a.y+b.y)/2+dx/length*k;
    route.setAttribute('d','M'+a.x+' '+a.y+' Q'+mx+' '+my+' '+b.x+' '+b.y);
    trail.setAttribute('d',route.getAttribute('d'));
    arrival.setAttribute('cx',String(b.x));arrival.setAttribute('cy',String(b.y));
    routeLength=route.getTotalLength();
    if(changed){delivery=0;running=false;setCourier(0)}
    statusCopy();
  }
  function openLetter(){
    if(paper.dataset.open==='true')return;
    paper.dataset.open='true';envelope.setAttribute('aria-expanded','true');envelope.disabled=true;
    envelope.tabIndex=-1;
    // Move keyboard focus away from the now-folded control, without page scroll.
    if(document.activeElement===envelope)$('#letter').focus({preventScroll:true});
  }
  envelope.addEventListener('click',openLetter);
  for(const el of [to,date,$('#message'),$('#from')])el.addEventListener('change',()=>{openLetter();syncChart()});
  for(const el of [$('#message'),$('#from')])el.addEventListener('input',openLetter);
  $('#scenes').addEventListener('click',e=>{if(e.target.closest('button:not([aria-disabled=true])'))openLetter()});
  $('#inspire').addEventListener('click',openLetter);
  function checkSeal(){
    const next=!download.disabled;
    if(next===sealed)return;
    sealed=next;paper.dataset.sealed=String(sealed);chart.dataset.sealed=String(sealed);
    if(sealed){
      openLetter();syncChart();delivery=paused?1:0;running=!paused;
      paper.classList.remove('stamp-flash');void paper.offsetWidth;paper.classList.add('stamp-flash');
    }else{running=false;delivery=0;paper.classList.remove('stamp-flash')}
    setCourier(delivery);statusCopy();
  }
  new MutationObserver(checkSeal).observe(download,{attributes:true,attributeFilter:['disabled']});
  document.addEventListener('lylanguage',()=>{syncChart();statusCopy();updateMotionLabel()});
  addEventListener('pageshow',syncChart);

  function menuState(open){
    header.classList.toggle('nav-open',open);menu.setAttribute('aria-expanded',String(open));
    menu.querySelector('path').setAttribute('d',open?'m5 5 14 14M5 19 19 5':'M2.5 6h19m-19 6h19m-19 6h19');
  }
  document.documentElement.classList.add('enhanced');
  menu.addEventListener('click',()=>menuState(menu.getAttribute('aria-expanded')!=='true'));
  $('#navigation').addEventListener('click',e=>{if(e.target.closest('a'))menuState(false)});
  document.addEventListener('keydown',e=>{if(e.key==='Escape'&&header.classList.contains('nav-open')){menuState(false);menu.focus({preventScroll:true})}});
  document.addEventListener('click',e=>{if(!header.contains(e.target))menuState(false)});
  document.addEventListener('focusin',e=>{if(!header.contains(e.target))menuState(false)});
  matchMedia('(max-width:900px)').addEventListener('change',()=>menuState(false));
  function scroll(){header.classList.toggle('scrolled',scrollY>24)}
  addEventListener('scroll',scroll,{passive:true});scroll();

  let idleTimer=0;
  function steady(){
    body.dataset.postalIdle='false';clearTimeout(idleTimer);
    idleTimer=setTimeout(()=>{
      const focus=document.activeElement;
      if(!document.hidden&&!focus?.closest('.stationery,#paper,#orbit-map,dialog'))body.dataset.postalIdle='true';
    },2100);
  }
  for(const event of ['pointermove','pointerdown','keydown','input','focusin','focusout'])document.addEventListener(event,steady,{passive:true});
  addEventListener('scroll',steady,{passive:true});document.addEventListener('visibilitychange',steady);steady();

  const points=Array.from({length:56},(_,i)=>({x:(i*.61803398875)%1,y:(i*.754877666)%1,r:.55+(i%5)*.26,phase:i*1.89}));
  function resize(){
    w=innerWidth;h=innerHeight;const d=Math.min(2,devicePixelRatio||1);
    motion.width=Math.round(w*d);motion.height=Math.round(h*d);ctx.setTransform(d,0,0,d,0,0);drawSky();
  }
  function glow(x,y,r,alpha){
    const g=ctx.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,'rgba(195,216,255,'+alpha+')');g.addColorStop(1,'rgba(195,216,255,0)');
    ctx.fillStyle=g;ctx.fillRect(x-r,y-r,r*2,r*2);
  }
  function drawSky(){
    ctx.clearRect(0,0,w,h);
    const s=elapsed;
    glow(w*(.12+.09*Math.sin(s*.32)),h*(.34+.05*Math.sin(s*.38)),Math.max(w,h)*.33,.065+.035*Math.sin(s*.44));
    glow(w*(.86+.05*Math.sin(s*.43)),h*(.76+.08*Math.sin(s*.39)),Math.max(w,h)*.28,.07+.035*Math.cos(s*.51));
    for(const p of points){
      const x=p.x*w+Math.sin(s*.2+p.phase)*10,y=p.y*h+Math.cos(s*.17+p.phase)*8;
      const a=.12+.64*Math.pow(.5+.5*Math.sin(s*.82+p.phase),2.5);
      ctx.fillStyle='rgba(228,238,255,'+a+')';ctx.beginPath();ctx.arc(x,y,p.r,0,Math.PI*2);ctx.fill();
      if(p.r>1.3)glow(x,y,7,a*.28);
    }
    sparks=sparks.filter(p=>elapsed-p.t<.9);
    for(const p of sparks){
      const age=elapsed-p.t,a=Math.max(0,1-age/.9),r=5+age*19;glow(p.x,p.y,r*2,a*.28);
      ctx.strokeStyle='rgba(239,222,180,'+a*.85+')';ctx.lineWidth=1;ctx.beginPath();
      ctx.moveTo(p.x-r,p.y);ctx.lineTo(p.x+r,p.y);ctx.moveTo(p.x,p.y-r);ctx.lineTo(p.x,p.y+r);ctx.stroke();
    }
  }
  function tick(ts){
    if(paused||document.hidden)return;
    if(!last)last=ts;
    const dt=Math.min(80,ts-last)/1000;
    if(dt>=.026){
      last=ts;elapsed+=dt;drawSky();
      if(running){
        delivery=Math.min(1,delivery+dt/3.2);setCourier(delivery);
        if(delivery===1){running=false;statusCopy()}
      }
    }
    frame=requestAnimationFrame(tick);
  }
  function updateMotionLabel(){
    control.setAttribute('aria-pressed',String(paused));control.querySelector('path').setAttribute('d',paused?'M8 5l12 7-12 7z':'M9 5v14M15 5v14');
    control.setAttribute('aria-label',paused?t('继续星空动画','Resume sky animation'):t('暂停星空动画','Pause sky animation'));
    body.dataset.motionPaused=String(paused);
  }
  function setMotion(){
    updateMotionLabel();cancelAnimationFrame(frame);last=0;
    if(!paused&&!document.hidden)frame=requestAnimationFrame(tick);
  }
  control.addEventListener('click',()=>{paused=!paused;setMotion()});
  reduced.addEventListener('change',e=>{paused=e.matches;if(paused&&running){running=false;delivery=1;setCourier(1);statusCopy()}setMotion()});
  document.addEventListener('visibilitychange',setMotion);
  document.addEventListener('pointerdown',e=>{
    if(!paused&&!e.target.closest('button,a,input,textarea,select,summary,dialog,canvas'))sparks.push({x:e.clientX,y:e.clientY,t:elapsed});
  });
  addEventListener('resize',()=>{resize();syncChart()},{passive:true});resize();syncChart();checkSeal();setMotion();
})();
