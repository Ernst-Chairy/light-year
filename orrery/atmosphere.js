(() => {
  'use strict';
  const {$,t}=LY, c=$('#observatory-motion'), ctx=c.getContext('2d');
  const reduce=matchMedia('(prefers-reduced-motion: reduce)'), control=$('#motion-control');
  const header=$('#masthead'),menu=$('#menu-toggle');
  document.documentElement.classList.add('enhanced');
  function closeMenu(){header.classList.remove('nav-open');menu.setAttribute('aria-expanded','false');menu.querySelector('path').setAttribute('d','M2.5 6h19m-19 6h19m-19 6h19')}
  menu.onclick=()=>{const open=header.classList.toggle('nav-open');menu.setAttribute('aria-expanded',String(open));menu.querySelector('path').setAttribute('d',open?'m5 5 14 14M5 19 19 5':'M2.5 6h19m-19 6h19m-19 6h19')};
  $('#navigation').addEventListener('click',e=>{if(e.target.closest('a'))closeMenu()});
  document.addEventListener('keydown',e=>{if(e.key==='Escape'&&header.classList.contains('nav-open')){closeMenu();menu.focus({preventScroll:true})}});
  const scroll=()=>header.classList.toggle('scrolled',scrollY>24);addEventListener('scroll',scroll,{passive:true});scroll();
  let w,h,elapsed=0,previous=0,last=0,frame=0,paused=reduce.matches,sparks=[];
  const points=Array.from({length:72},(_,i)=>({x:(i*.61803398875)%1,y:(i*.754877666)%1,r:.6+(i%5)*.31,phase:i*1.87}));
  const cloud=document.createElement('canvas');cloud.width=640;cloud.height=180;const gctx=cloud.getContext('2d');
  // Painted nebulous dust texture, generated once and then moved as coherent clouds.
  for(let i=0;i<38;i++){const x=(i*.61803%1)*640,y=90+Math.sin(i*2.7)*34,rx=38+(i%7)*12,ry=12+(i%6)*8;gctx.save();gctx.translate(x,y);gctx.scale(rx,ry);const g=gctx.createRadialGradient(0,0,.03,0,0,1);g.addColorStop(0,'rgba(139,172,255,.12)');g.addColorStop(.55,'rgba(110,142,235,.05)');g.addColorStop(1,'rgba(110,142,235,0)');gctx.fillStyle=g;gctx.fillRect(-1,-1,2,2);gctx.restore()}
  gctx.globalCompositeOperation='destination-in';const edge=gctx.createLinearGradient(0,0,640,0);edge.addColorStop(0,'#fff0');edge.addColorStop(.18,'#fff');edge.addColorStop(.82,'#fff');edge.addColorStop(1,'#fff0');gctx.fillStyle=edge;gctx.fillRect(0,0,640,180);gctx.globalCompositeOperation='source-over';
  function resize(){w=innerWidth;h=innerHeight;const d=Math.min(2,devicePixelRatio||1);c.width=Math.round(w*d);c.height=Math.round(h*d);ctx.setTransform(d,0,0,d,0,0);if(paused)draw(elapsed)}
  function glow(x,y,r,alpha){const g=ctx.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,'rgba(185,214,255,'+alpha+')');g.addColorStop(1,'rgba(185,214,255,0)');ctx.fillStyle=g;ctx.fillRect(x-r,y-r,r*2,r*2)}
  function band(x,y,ww,hh,angle,alpha){ctx.save();ctx.translate(x,y);ctx.rotate(angle);ctx.globalAlpha=alpha;ctx.drawImage(cloud,-ww/2,-hh/2,ww,hh);ctx.restore()}
  function meteor(s,phase,period,side){const q=(s+phase)%period;if(q>1.2)return;const u=q/1.2, x=(side?.84:.21)*w-u*w*.19, y=(side?.09:.21)*h+u*h*.23, len=Math.min(150,w*.22),alpha=Math.sin(Math.PI*u)*.88;const g=ctx.createLinearGradient(x+len,y-len*.49,x,y);g.addColorStop(0,'rgba(203,227,255,0)');g.addColorStop(.68,'rgba(164,202,255,'+alpha*.48+')');g.addColorStop(1,'rgba(241,248,255,'+alpha+')');ctx.strokeStyle=g;ctx.lineWidth=1.4;ctx.beginPath();ctx.moveTo(x+len,y-len*.49);ctx.lineTo(x,y);ctx.stroke();glow(x,y,8,alpha*.30)}
  function draw(s){ctx.clearRect(0,0,w,h);
    // Slow but unmistakable layered motion remains around the edges of the instrument.
    band(w*(.81+.095*Math.sin(s*.45)),h*(.13+.047*Math.sin(s*.63)),w*.60,h*.30,-.27,.42+.19*Math.sin(s*.52));
    band(w*(.17+.11*Math.sin(s*.38+1.7)),h*(.84+.045*Math.sin(s*.61+1)),w*.70,h*.31,.36,.42+.19*Math.sin(s*.63+1.1));
    glow(w*(.87+.026*Math.sin(s*.53)),h*.18,w*.20,.04+.045*(1+Math.sin(s*.84)));
    for(const p of points){const x=p.x*w+Math.sin(s*.17+p.phase)*8,y=p.y*h+Math.cos(s*.15+p.phase)*5,alpha=.12+.68*Math.pow(.5+.5*Math.sin(s*.77+p.phase),3);ctx.fillStyle='rgba(216,235,255,'+alpha+')';ctx.beginPath();ctx.arc(x,y,p.r,0,Math.PI*2);ctx.fill();if(p.r>1.55)glow(x,y,6,alpha*.3)}
    if(!paused){meteor(s,.32,5.4,true);meteor(s,2.6,7.2,false)}
    const now=performance.now()/1000;sparks=sparks.filter(p=>now-p.t<.95);for(const p of sparks){const q=now-p.t,a=(1-q)*.8,r=6+q*15;glow(p.x,p.y,r*2,a*.25);ctx.strokeStyle='rgba(232,242,255,'+a+')';ctx.lineWidth=1;ctx.beginPath();ctx.moveTo(p.x-r,p.y);ctx.lineTo(p.x+r,p.y);ctx.moveTo(p.x,p.y-r);ctx.lineTo(p.x,p.y+r);ctx.stroke()}}
  function tick(ts){if(paused||document.hidden)return;if(ts-last>=33){elapsed+=previous?Math.min(90,ts-previous)/1000:.033;last=previous=ts;draw(elapsed)}frame=requestAnimationFrame(tick)}
  function setMotion(){control.setAttribute('aria-pressed',String(paused));control.querySelector('path').setAttribute('d',paused?'M8 5l12 7-12 7z':'M9 5v14M15 5v14');control.setAttribute('aria-label',paused?t('继续星空动画','Resume sky animation'):t('暂停星空动画','Pause sky animation'));cancelAnimationFrame(frame);previous=last=0;if(!paused&&!document.hidden)frame=requestAnimationFrame(tick)}
  control.onclick=()=>{paused=!paused;setMotion()};reduce.addEventListener('change',e=>{paused=e.matches;setMotion()});document.addEventListener('lylanguage',setMotion);document.addEventListener('visibilitychange',setMotion);
  document.addEventListener('pointerdown',e=>{if(!paused&&!e.target.closest('button,a,input,select,summary,dialog'))sparks.push({x:e.clientX,y:e.clientY,t:performance.now()/1000})});
  resize();draw(0);addEventListener('resize',resize);setMotion();
})();
