(() => {
  'use strict';
  const {$, t, read, save, stamp, notify} = LY;
  const O = Orbit, {sin,cos,PI,round,min,max,abs} = Math, tau = 2*PI;
  const canvas = $('#space'), ctx = canvas.getContext('2d');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  let viewFocus = false, camera = {z:1,dx:0,dy:0}, cameraTween = null, cameraFrame = 0;
  const day = $('#date');
  const today = () => O.parse(O.date(min(O.max,max(O.min,Date.now()))));
  const params = new URLSearchParams(location.search);
  const target = params.get('planet');
  const start = O.parse(params.get('date'));
  let now = Number.isFinite(start)?start:today(), run = false, selected = /^[0-7]$/.test(target)?Number(target):2, spaced = true, tilt = .97, spin = .42;
  let width, height, scale, hits, frame, previous;
  const visits = read('orrery.v1',[]);
  const touched = new Set((Array.isArray(visits)?visits:[]).filter(i=>O.names[i]));
  const buttons = O.names.map((_,i)=>{
    const b = document.createElement('button');
    b.style.setProperty('--tint',O.colors[i]);
    b.onclick = ()=>choose(i);
    $('#planets').append(b);
    return b;
  });
  const insights = [
    ['观察太阳附近这条偏心的轨道。把时间调到每秒十天，水星不到九秒就能绕一圈。','Try ten days per second. Mercury completes its off-center orbit in under nine seconds.'],
    ['把时间拨快，看看金星如何从内侧超过地球。两颗行星在太阳同侧时，光的旅程也会缩短。','Watch Venus overtake Earth on the inside track. Light has a shorter journey when the two lie on the same side of the Sun.'],
    ['仰望太阳时，你看到的是大约八分钟前的它。换个日期，看看这段时间会怎样变化。','Sunlight takes about eight minutes to reach us. Change the date to see how this delay varies.'],
    ['地球绕太阳跑得更快。加快时间，看它追上火星时，两颗行星之间的光行时会有多短。','Earth takes less time to orbit the Sun. Watch the light delay shrink as it catches up with Mars.'],
    ['切换到等比例轨道，看看火星和木星之间有多远。木星绕行一圈，地球已过了将近十二年。','Switch to proportional distances to see the gap beyond Mars. Nearly twelve years pass on Earth in one orbit of Jupiter.'],
    ['把速度调到每秒一年，看土星慢慢绕行。它的一年，相当于地球上的近三十年。','Set the clock to a year per second. A single year on this ringed world spans nearly thirty Earth years.'],
    ['在轨道仪里选定一个年份，再把日期往后拨八十四年。天王星会回到几乎相同的方向。','Pick a date before 1966 and jump ahead 84 years. Uranus will be almost back at its starting point.'],
    ['从太阳出发，即使以光速前进，抵达这条遥远的轨道也要四个多小时。','Even at the speed of light, traveling from the Sun to this distant orbit takes more than four hours.']
  ];
  function choose(i) {
    selected = i;
    approach(true);
    touched.add(i);
    save('orrery.v1',[...touched]);
    if(touched.size>=3) stamp('orrery');
    refresh();
  }
  function glow(c,x,y,r,color) {
    const g = c.createRadialGradient(x,y,0,x,y,r);
    g.addColorStop(0,color);
    g.addColorStop(1,'transparent');
    c.fillStyle = g;
    c.fillRect(x-r,y-r,r*2,r*2);
  }
  function disk(c,x,y,r,fill) {
    c.fillStyle=fill;
    c.beginPath(); c.arc(x,y,r,0,tau); c.fill();
  }
  // Paint each planet in local coordinates so the detail panel and the sky agree.
  function globe(c,i,x,y,r,angle) {
    const color = O.colors[i];
    c.save(); c.translate(x,y); c.scale(r,r);
    glow(c,0,0,1.75,color+'69');
    c.rotate(i===5?-.34:.24);
    function rings(begin,end) {
      for(const [radius,w,tint] of [[1.46,.34,'#f6ddaa80'],[1.73,.1,'#e6bb8dcb'],[1.88,.05,'#ffedc8aa']]){
        c.beginPath(); c.ellipse(0,0,radius,radius*.26,0,begin,end);
        c.strokeStyle=tint; c.lineWidth=w; c.stroke();
      }
    }
    if(i===5) rings(PI,tau);
    c.save(); disk(c,0,0,1,i===2?'#418ddb':color); c.clip();
    if(i===2){
      c.fillStyle='#98bf8a';
      for(const points of [
        [[-1,-.52],[-.52,-.94],[-.12,-.86],[-.32,-.73],[-.15,-.65],[-.36,-.58],[-.23,-.43],[-.46,-.32],[-.55,-.1],[-.4,.01],[-.61,-.06],[-.83,-.34]],
        [[-.39,.01],[-.16,.04],[-.09,.18],[.14,.21],[.01,.5],[-.1,.56],[-.24,.84],[-.3,.68],[-.29,.33],[-.47,.13]],
        [[.22,-.21],[.6,-.21],[.72,.04],[.91,.04],[.7,.24],[.66,.53],[.49,.66],[.45,.43],[.38,.19],[.18,.17],[.09,-.05]],
        [[.08,-.76],[.33,-.97],[.89,-.66],[1,-.09],[.79,-.05],[.52,-.43],[.36,-.34],[.4,-.49],[.17,-.31],[.04,-.33],[.19,-.56]]
      ]){
        c.beginPath();for(const [a,b] of points)c.lineTo(a,b);c.closePath();c.fill();
      }
      c.strokeStyle='#ffffff8c';c.lineWidth=.05;
      for(const [x,y,w] of [[-.91,-.51,1.1],[-.21,-.47,.88],[-1,-.25,.57],[-.43,.01,.6],[.14,.6,.9],[-.88,.4,.78],[-.23,.75,.81]]){
        c.beginPath();c.moveTo(x,y);c.bezierCurveTo(x+w*.4,y+.1,x+w*.7,y-.05,x+w,y-.2);c.stroke();
      }
    }
    if(i===0) for(let j=1;j<19;j++)disk(c,cos(j*14),sin(j*9)*.83,.06+(j%4)*.036,'#8c716555');
    else if(i!==2) for(let j=0;j<21;j++){
      c.strokeStyle=j%3 ? '#fff' : '#8d4328';
      c.globalAlpha=(i===4 ? .35 : .11)*(.65+.35*sin(j*13));
      c.lineWidth=.03+.08*(1+cos(j*23))*.5;
      const y=-1+j/10;
      c.beginPath(); c.moveTo(-1,y); c.quadraticCurveTo(-.1,y+.17,1,y+.035); c.stroke();
    }
    c.globalAlpha=1;
    c.rotate(angle-(i===5?-.34:.24));
    const shadow=c.createRadialGradient(.62,0,0,.64,0,1.55);
    shadow.addColorStop(0,'#ffffff44'); shadow.addColorStop(.36,'#0915350a');
    shadow.addColorStop(.83,'#000c22c0'); shadow.addColorStop(1,'#040c1cf0');
    disk(c,0,0,1,shadow);
    c.restore();
    if(i===5) rings(0,PI);
    c.restore();
  }
  function approach(active) {
    viewFocus=active;
    $('#overview').hidden=!active;
    cancelAnimationFrame(cameraFrame);
    cameraTween=reduced.matches ? null : {from:{...camera},start:performance.now()};
    function step(){
      paint();
      if(cameraTween)cameraFrame=requestAnimationFrame(step);
    }
    step();
  }
  function resize() {
    width = canvas.clientWidth; height = canvas.clientHeight;
    scale = min(2,window.devicePixelRatio||1);
    canvas.width = round(width*scale);
    canvas.height = round(height*scale);
    ctx.setTransform(scale,0,0,scale,0,0);
    paint();
  }
  function paint(){
    if(!width||!height)return;
    const data=O.names.map((_,i)=>O.elements(i,now)), cx=width/2,cy=height/2+5;
    const radius=min(width*.440,(height-92)/2/(cos(tilt)+.024));
    const small = width<510;
    const planetSize=(small ? .74 : 1)*(spaced?1:.72);
    const baseProject=([x,y,z],i)=>{
      const r=spaced?radius*(i+1.4)/8.65/data[i].a:radius/30.6;
      return [cx+(x*cos(spin)-y*sin(spin))*r,cy-((x*sin(spin)+y*cos(spin))*cos(tilt)+z*sin(tilt))*r];
    };
    const target=baseProject(data[selected].xyz,selected);
    const z=viewFocus ? (small?1.17:1.34) : 1;
    // The same uniform camera scale transforms every orbit and planet. A
    // partial pan approaches the selected planet while preserving context.
    const dx=viewFocus ? max(-width*.20,min(width*.20,(cx-target[0])*z*.64)) : 0;
    const dy=viewFocus ? max(-height*.20,min(height*.20,(cy-target[1])*z*.64)) : 0;
    const goal={z,dx,dy};
    if(cameraTween){
      const u=min(1,max(0,(performance.now()-cameraTween.start)/700)),ease=u*u*(3-2*u);
      camera={z:cameraTween.from.z+(goal.z-cameraTween.from.z)*ease,dx:cameraTween.from.dx+(goal.dx-cameraTween.from.dx)*ease,dy:cameraTween.from.dy+(goal.dy-cameraTween.from.dy)*ease};
      if(u>=1)cameraTween=null;
    }else camera=goal;
    const transform=([x,y])=>[cx+(x-cx)*camera.z+camera.dx,cy+(y-cy)*camera.z+camera.dy];
    const project=(xyz,i)=>transform(baseProject(xyz,i));
    const [sx,sy]=transform([cx,cy]);
    ctx.clearRect(0,0,width,height);
    data.forEach((d,i)=>{
      ctx.beginPath();
      for(let k=0;k<=144;k++) ctx.lineTo(...project(d.position(k*tau/144),i));
      ctx.strokeStyle=i===selected?'#c2e2fff2':'#a8c9f16b';
      ctx.lineWidth=i===selected?2.1:1;
      if(i===selected){ctx.shadowColor='#a7d2ff';ctx.shadowBlur=7;}
      ctx.stroke();ctx.shadowBlur=0;
    });
    const sr=(small?10:16)*(spaced?1:.6)*camera.z;
    glow(ctx,sx,sy,sr*6,'#f2a85c83'); glow(ctx,sx,sy,sr*2.5,'#ffd17ed9');
    disk(ctx,sx,sy,sr,'#ffd486'); disk(ctx,sx,sy,sr*.86,'#fff8dc');
    hits=data.map((d,i)=>{
      const [x,y]=project(d.xyz,i);
      return {x,y,r:[4,6,7,5,13,10,8,8][i]*planetSize*Math.sqrt(camera.z),i};
    });
    const order=hits.filter(p=>p.i!==selected).concat(hits[selected]);
    for(const {x,y,r,i} of order) {
      globe(ctx,i,x,y,r,Math.atan2(sy-y,sx-x));
      if(i===selected){
        ctx.beginPath();ctx.arc(x,y,r+5,0,tau); ctx.strokeStyle='#ffdfa6'; ctx.lineWidth=1.4; ctx.stroke();
      }
    }
    const boxes=hits.map(({x,y,r})=>[x-r-2,y-r-2,x+r+2,y+r+2]);
    boxes.push([sx-sr,sy-sr,sx+sr,sy+sr],[width-260,0,width,44],[0,height-28,185,height]);
    ctx.font=(small?'11':'13')+'px system-ui, sans-serif';
    ctx.textAlign='center'; ctx.textBaseline='middle';
    for(const {x,y,r,i} of order.reverse()){
      const label=t(...O.names[i]), half=ctx.measureText(label).width/2+3;
      for(const [dx,dy] of [[0,-1],[0,1],[1,0],[-1,0],[1,1],[-1,-1]]){
        const a=x+dx*(half+r+6), b=y+dy*(r+15);
        if(a-half<2||b<9||a+half>width-2||b>height-9)continue;
        if(boxes.some(([l,u,h,d])=>a+half>l&&a-half<h&&b+9>u&&b-9<d)) continue;
        boxes.push([a-half,b-9,a+half,b+9]);
        ctx.lineWidth=3;ctx.strokeStyle='#08102dcc';ctx.strokeText(label,a,b);
        ctx.fillStyle=i===selected?'#f4faff':'#dbe8fc';ctx.fillText(label,a,b);
        break;
      }
    }
    const sun=O.distance(data[selected].xyz);
    const dist=selected===2 ? sun : O.distance(data[selected].xyz,data[2].xyz);
    $('#solar').textContent=sun.toFixed(3)+' AU';
    const seconds=round(O.lightTime(dist));
    $('#distance').textContent=t((dist*14959.787).toFixed(0)+' 万公里',(dist*149.59787).toFixed(1)+' M km');
    $('#delay').textContent=Math.floor(seconds/60)+t(' 分 ',' min ')+(seconds%60)+t(' 秒',' s');
    $('#mail').href='/postcards/?planet='+(selected===2?'sun':selected)+'&date='+O.date(now);
    if(day.value!==O.date(now)&&document.activeElement!==day)day.value=O.date(now);
  }
  function refresh(){
    const i=selected;
    buttons.forEach((btn,n)=>{
      btn.textContent=t(...O.names[n]);
      btn.setAttribute('aria-pressed',n===i);
    });
    $('#position').textContent=t('第 0'+(i+1)+' 颗行星','PLANET 0'+(i+1));
    $('#name').textContent=t(...O.names[i]);
    $('#insight').textContent=t(...insights[i]);
    $('#origin').textContent=i===2?t('日地距离','Sun to Earth'):t('距地球','From Earth');
    const period=O.elements(i,now).period;
    $('#period').textContent=i<4?period.toFixed(1)+t(' 天',' days'):(period/365.256).toFixed(2)+t(' 年',' years');
    $('#mail').textContent=t('写给','Write to ')+(i===2?t('太阳','the Sun'):t(...O.names[i]))+' →';
    $('#progress').textContent=t('已探索 ','Explored ')+touched.size+'/8';
    const c=$('#portrait').getContext('2d');
    c.clearRect(0,0,208,168);
    globe(c,i,104,84,i===5?52:68,-2.5);
    $('#scale').textContent=spaced?t('等比例轨道','True scale'):t('拉开轨道','Space out');
    $('#tilt').textContent=tilt===0?t('斜视','Tilt'):t('俯视','Top view');
    $('#legend').textContent=(spaced?t('轨道等距','Spaced orbits'):t('轨道等比例','Proportional orbits'))+t(' · 星体放大',' · Bodies enlarged');
    $('#run').textContent=run?t('Ⅱ 暂停','Ⅱ Pause'):t('▶ 播放','▶ Play');
    paint();
  }
  function tick(ts){
    if(!run)return;
    now=min(O.max,now+max(0,min(150,ts-previous))*O.DAY*Number($('#speed').value)/1000);
    previous=ts;
    if(now>=O.max){
      play(false);
      notify(t('已到 2050 年末，换个日期继续吧。','End of 2050. Pick an earlier date to continue.'));
    }else{
      paint();
      frame=requestAnimationFrame(tick);
    }
  }
  function play(playing){
    run=playing;
    cancelAnimationFrame(frame);
    if(run){
      previous=performance.now();
      frame=requestAnimationFrame(tick);
    }
    refresh();
  }
  $('#run').onclick=()=>play(!run);
  $('#scale').onclick=()=>{spaced=!spaced;approach(false);refresh();};
  $('#overview').onclick=()=>approach(false);
  $('#tilt').onclick=()=>{tilt=tilt===0 ? .97 : 0;refresh();};
  $('#today').onclick=()=>{now=today();play(false);};
  day.onfocus=()=>play(false);
  day.onchange=()=>{
    const value=O.parse(day.value);
    if(Number.isFinite(value)){now=value;play(false);}
  };
  day.onblur=()=>{
    if(Number.isFinite(O.parse(day.value)))return;
    day.value=O.date(now);
    notify(t('请选择 1800 至 2050 年内的日期。','Choose a date from 1800 through 2050.'));
  };
  let drag;
  canvas.onpointerdown=e=>{
    drag={x:e.clientX,y:e.clientY,a:spin};
    canvas.setPointerCapture(e.pointerId);
  };
  canvas.onpointermove=e=>{
    if(!drag)return;
    const diff=e.clientX-drag.x;
    if(abs(diff)>4||drag.moved){drag.moved=true;spin=drag.a+diff*4/width;paint();}
  };
  canvas.onpointerup=e=>{
    if(drag&&!drag.moved&&abs(drag.y-e.clientY)<10){
      const b=canvas.getBoundingClientRect();
      const distance=p=>Math.hypot(e.clientX-b.left-p.x,e.clientY-b.top-p.y);
      const nearest=hits.slice().sort((a,b)=>distance(a)-distance(b))[0];
      if(nearest&&distance(nearest)<max(15,nearest.r+6)) choose(nearest.i);
    }
    drag=null;
  };
  canvas.onpointercancel=()=>{drag=null;};
  canvas.addEventListener('keydown',e=>{if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();spin+=(e.key==='ArrowLeft'?-1:1)*.15;paint();}else if(e.key==='Escape'){approach(false);}});
  reduced.addEventListener('change',()=>{if(reduced.matches){cameraTween=null;cancelAnimationFrame(cameraFrame);paint();}});
  document.addEventListener('lylanguage',refresh);
  document.addEventListener('visibilitychange',()=>{if(document.hidden)play(false);});
  new ResizeObserver(resize).observe(canvas);
  resize();
  refresh();
  if(matchMedia('(max-width:760px)').matches)$('#planet-details').open=false;
})();
