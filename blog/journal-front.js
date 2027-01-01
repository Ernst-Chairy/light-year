/* Independent, read-only front-page atmosphere. No account or stored data. */
(() => {
  'use strict';
  if (!document.body.classList.contains('journal-front')) return;
  const search = document.querySelector('.journal-search');
  const query = new URLSearchParams(location.search);
  if (search && ['q','topic','date','sort'].some(k=>query.has(k))) search.open = true;
  const button = document.querySelector('#journal-motion');
  const canvas = document.querySelector('.journal-stars');
  const context = canvas?.getContext('2d');
  if (!button || !context) return;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  let width=0,height=0,pixelRatio=1,stars=[],meteor=null,bursts=[],frame=0,last=0,nextMeteor=0,paused=reduced.matches;
  const random = (min,max) => min+Math.random()*(max-min);
  const makeStar = () => ({x:random(0,1),y:random(.015,.75),r:random(.45,1.45),phase:random(0,Math.PI*2),rate:random(.5,1.3),warm:Math.random()<.17});
  function resize() {
    width=innerWidth; height=innerHeight; pixelRatio=Math.min(devicePixelRatio || 1,1.6);
    canvas.width=Math.round(width*pixelRatio); canvas.height=Math.round(height*pixelRatio);
    context.setTransform(pixelRatio,0,0,pixelRatio,0,0);
    stars=Array.from({length:Math.min(116,Math.max(55,Math.round(width/13)))},makeStar);
    draw(performance.now());
  }
  function newbornMeteor(now,x=random(width*.33,width*.92),y=random(height*.05,height*.37)) {
    return {start:now,x,y,dx:-random(130,260),dy:random(95,165),duration:random(900,1400)};
  }
  function draw(now) {
    context.clearRect(0,0,width,height);
    for (const s of stars) {
      const brightness=.12+.67*(.5+.5*Math.sin(now*.001*s.rate+s.phase));
      const x=s.x*width,y=s.y*height,r=s.r;
      context.fillStyle=s.warm?`rgba(255,218,164,${brightness})`:`rgba(195,219,255,${brightness})`;
      context.beginPath();context.arc(x,y,r,0,Math.PI*2);context.fill();
      if (r>1.2 && brightness>.6) {
        context.strokeStyle=`rgba(195,219,255,${brightness*.35})`;
        context.beginPath();context.moveTo(x-3,y);context.lineTo(x+3,y);context.moveTo(x,y-3);context.lineTo(x,y+3);context.stroke();
      }
    }
    if (!paused && !document.hidden && now>=nextMeteor) {
      meteor=newbornMeteor(now);nextMeteor=now+random(5100,8300);
    }
    if (meteor) {
      const progress=(now-meteor.start)/meteor.duration;
      if (progress>=1) meteor=null;
      else if(progress>=0){
        const x=meteor.x+meteor.dx*progress,y=meteor.y+meteor.dy*progress;
        const tailX=x-meteor.dx*.42,tailY=y-meteor.dy*.42;
        const alpha=Math.sin(Math.PI*progress)*.95;
        const gradient=context.createLinearGradient(tailX,tailY,x,y);
        gradient.addColorStop(0,'rgba(152,193,255,0)');
        gradient.addColorStop(.75,`rgba(171,211,255,${alpha*.64})`);
        gradient.addColorStop(1,`rgba(255,238,204,${alpha})`);
        context.strokeStyle=gradient;context.lineWidth=1.45;
        context.beginPath();context.moveTo(tailX,tailY);context.lineTo(x,y);context.stroke();
        context.fillStyle=`rgba(255,244,220,${alpha})`;context.beginPath();context.arc(x,y,1.5,0,Math.PI*2);context.fill();
      }
    }
    bursts=bursts.filter(b=>now-b.start<900);
    for(const b of bursts){
      const t=(now-b.start)/900,a=(1-t)**2;
      context.strokeStyle=`rgba(247,214,165,${a*.8})`;context.lineWidth=1.2;
      for(let i=0;i<8;i++){const q=i*Math.PI/4,beg=5+t*10,end=beg+10*(1-t);context.beginPath();context.moveTo(b.x+Math.cos(q)*beg,b.y+Math.sin(q)*beg);context.lineTo(b.x+Math.cos(q)*end,b.y+Math.sin(q)*end);context.stroke();}
    }
  }
  function tick(now){
    frame=0;
    if(paused||document.hidden)return;
    if(now-last>1000/26){draw(now);last=now;}
    frame=requestAnimationFrame(tick);
  }
  function start(){if(!frame && !paused && !document.hidden){nextMeteor=performance.now()+2500;frame=requestAnimationFrame(tick);}}
  function update(){
    document.body.dataset.motion=paused?'paused':'moving';
    button.setAttribute('aria-pressed',String(paused));
    const label=button.querySelector('[data-en]');
    if(label){label.dataset.zh=paused?'恢复星光':'暂停星光';label.dataset.en=paused?'Resume sky':'Pause sky';label.textContent=/^zh/.test(document.documentElement.lang)?label.dataset.zh:label.dataset.en;}
    if(paused){cancelAnimationFrame(frame);frame=0;meteor=null;bursts=[];draw(performance.now());}
    else start();
  }
  button.hidden=false;
  button.addEventListener('click',()=>{paused=!paused;update();});
  reduced.addEventListener('change',e=>{paused=e.matches;update();});
  document.addEventListener('visibilitychange',()=>{if(document.hidden){cancelAnimationFrame(frame);frame=0;}else start();});
  window.addEventListener('resize',resize,{passive:true});
  document.addEventListener('pointerdown',e=>{
    if(paused||!e.isPrimary||e.target.closest('a,button,input,select,textarea,summary,label,article,.blog-header'))return;
    bursts.push({x:e.clientX,y:e.clientY,start:performance.now()});
    if(bursts.length>5)bursts.shift();
  },{passive:true});
  resize();update();
})();
