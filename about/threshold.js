/* About's painted floating island, plus the actual shared Home star engine. */
  const host=document.querySelector('.about-nightscape');
  const painting=host?.querySelector('img');
  const button=document.getElementById('about-motion');
  const island=document.getElementById('about-island-motion');
  if(!host||!painting||!button||!island)return;
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  const ic=island.getContext('2d',{alpha:true});
  let paused=reduced.matches,choice=false,artFrame=0,artPointer=0,iraf=0,itime=0,iprev=0,iw=0,ih=0,idpr=1,iready=false;
  const motionEnabled=()=>!paused;
  function positionPainting(){
    artFrame=0;
    // A fixed painting, independent of scroll; only the quiet pointer and
    // separately animated foreground clouds/motes alter its atmosphere.
    if(paused)return;
    host.style.setProperty('--art-x',artPointer.toFixed(2)+'px');
  }
  const schedule=()=>{if(!artFrame)artFrame=requestAnimationFrame(positionPainting)};
  function resizeIsland(){
    if(!ic)return;
    iw=host.clientWidth;ih=host.clientHeight;idpr=Math.min(devicePixelRatio||1,1.6);
    island.width=Math.round(iw*idpr);island.height=Math.round(ih*idpr);
    if(iready)drawIsland();
  }
  const lamp=(x,y,rx,ry,a,rgb)=>{
    ic.save();ic.translate(x,y);ic.scale(rx,ry);
    const g=ic.createRadialGradient(0,0,0,0,0,1);
    g.addColorStop(0,'rgba('+rgb+','+a+')');g.addColorStop(.48,'rgba('+rgb+','+a*.45+')');g.addColorStop(1,'rgba('+rgb+',0)');
    ic.fillStyle=g;ic.fillRect(-1,-1,2,2);ic.restore();
  };
  const leaves=Array.from({length:11},(_,i)=>({
    x:790-(i%5)*64,y:500+(i%6)*51,phase:i*.173,span:6.4+(i%5)*.72,
    drift:195+(i%4)*36,fall:101+(i%4)*35,r:4.5+(i%4)*1.1
  }));
  function drawIsland(){
    if(!ic||!iready||!iw||!ih)return;
    const t=itime,rect=painting.getBoundingClientRect(),scale=rect.width/1024;
    ic.setTransform(idpr,0,0,idpr,0,0);ic.clearRect(0,0,iw,ih);
    ic.save();ic.translate(rect.left,rect.top);ic.scale(scale,scale);
    // Actual painted cloud bands below the suspended island; the tree,
    // mountain silhouettes and island stone are never distorted.
    ic.save();ic.beginPath();ic.rect(270,1370,754,166);ic.clip();
    for(let y=1370;y<1536;y+=4){
      const depth=(y-1370)/166,dx=Math.sin(t*.78+y*.032)*(2+5*depth)+Math.sin(t*1.28+y*.09)*2;
      const dy=Math.sin(t*.68+y*.04)*(1.1+depth*1.4);
      ic.globalAlpha=Math.min(.76,(y-1370)/38);
      ic.drawImage(painting,270,Math.min(1532,Math.max(1370,y+dy)),754,4,270+dx,y,754,4.4);
    }
    ic.restore();
    // Moon, crown and cloud light are registered to their real painted locations.
    lamp(868,265,130,132,.09+.24*(.5+.5*Math.sin(t*.82+.5)),'255,229,163');
    lamp(744,605,190,143,.045+.15*(.5+.5*Math.sin(t*.91+2.2)),'255,211,131');
    lamp(740,1428,360,82,.05+.17*(.5+.5*Math.sin(t*.72+4.1)),'181,204,255');
    lamp(471,1205,215,110,.04+.10*(.5+.5*Math.sin(t*1.03+1)),'240,195,155');
    // A few slowly falling luminous leaves begin within the actual tree crown.
    // They wander in the same light and fade as they pass into the sky.
    for(const l of leaves){
      const progress=(t/l.span+l.phase)%1,alpha=Math.sin(Math.PI*progress)*.78;
      const x=l.x-l.drift*progress+17*Math.sin(progress*7.6+l.phase*15);
      const y=l.y+l.fall*progress+9*Math.sin(progress*10+l.phase*17);
      const r=l.r*(.75+.25*Math.sin(progress*8+l.phase));
      lamp(x,y,r*3,r*3,alpha*.38,'255,210,127');
      ic.save();ic.translate(x,y);ic.rotate(.65+progress*3.1+l.phase*8);
      ic.globalAlpha=alpha;ic.fillStyle='#fff1c9';ic.beginPath();
      ic.moveTo(0,-r);ic.quadraticCurveTo(r*1.3,-r*.18,0,r);ic.quadraticCurveTo(-r*.8,r*.12,0,-r);ic.fill();ic.restore();
    }
    ic.restore();
  }
  function islandTick(ts){
    iraf=0;if(paused||document.hidden||!iready)return;
    if(!iprev)iprev=ts;
    if(ts-iprev>=34){itime+=Math.min(110,ts-iprev)/1000;iprev=ts;drawIsland()}
    iraf=requestAnimationFrame(islandTick);
  }
  function syncIsland(){
    cancelAnimationFrame(iraf);iraf=0;iprev=0;
    if(!paused&&!document.hidden&&iready)iraf=requestAnimationFrame(islandTick);
  }
  function sync(){
    const zh=document.documentElement.lang.startsWith('zh');
    button.setAttribute('aria-pressed',String(paused));
    button.querySelector('.motion-glyph').textContent=paused?'▶':'Ⅱ';
    button.querySelector('.motion-label').textContent=paused?(zh?'恢复夜色':'Resume night'):(zh?'暂停夜色':'Pause night');
    host.dataset.motion=paused?'paused':'playing';
    document.body.dataset.starlight=paused?'off':'on';
    document.dispatchEvent(new Event('starlightchange'));schedule();syncIsland();
  }
  button.addEventListener('click',()=>{choice=true;paused=!paused;sync()});
  reduced.addEventListener('change',e=>{if(!choice||e.matches){paused=e.matches;sync()}});
  document.addEventListener('visibilitychange',syncIsland);
  window.addEventListener('resize',()=>{schedule();resizeIsland()},{passive:true});
  document.addEventListener('pointermove',e=>{if(e.pointerType==='mouse'&&!paused&&!reduced.matches){artPointer=(e.clientX/Math.max(1,innerWidth)-.5)*9;schedule()}},{passive:true});
  painting.decode().then(()=>{iready=true;resizeIsland();host.dataset.ready='true';button.hidden=false;sync()}).catch(()=>{button.hidden=false;sync()});
  schedule();
