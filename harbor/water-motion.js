/* Moonlit harbor motion: registered to the original waterfront artwork.
   The picture remains sharp. Only the water surface, mist and named lamps move.
   All animation is ornamental; no effect on the game or its saved state. */
(()=>{
'use strict';
const host=document.querySelector('.harbor-backdrop'), canvas=document.querySelector('#harbor-water-motion');
if(!host||!canvas)return;
const ctx=canvas.getContext('2d');if(!ctx)return;
const img=new Image(), W=1672,H=941, motion=window.matchMedia('(prefers-reduced-motion: reduce)');
const tau=Math.PI*2;let ready=false,last=0,elapsed=0,frame=0,ratio=1,viewW=0,viewH=0,dpr=1,ox=0,oy=0,paused=true;
const running=()=>document.body.dataset.motion==='playing'&&!document.hidden;
function resize(){
 dpr=Math.min(1.5,window.devicePixelRatio||1);viewW=host.clientWidth;viewH=host.clientHeight;
 canvas.width=Math.round(viewW*dpr);canvas.height=Math.round(viewH*dpr);
 ratio=Math.max(viewW/W,viewH/H);ox=(viewW-W*ratio)*(viewW<=viewH?.72:.5);oy=(viewH-H*ratio)*.5;
 if(ready)draw(elapsed);
}
function imagePass(t){
 // Mask only the sea. Keep the stone quay, sails, ships and tower completely still.
 ctx.save();ctx.beginPath();
 ctx.moveTo(0,696);ctx.lineTo(860,694);ctx.lineTo(931,700);ctx.lineTo(1050,717);
 ctx.lineTo(1220,719);ctx.lineTo(1375,727);ctx.lineTo(1445,749);ctx.lineTo(1510,754);
 ctx.lineTo(1508,802);ctx.lineTo(1490,941);ctx.lineTo(0,941);ctx.closePath();ctx.clip();
 // Draw actual reflected texture from the approved image, not a fake generic particle field.
 // Broad low-amplitude undulations and faster shallow ripples shift these bands.
 for(let y=695;y<H;y+=3){
   const depth=(y-695)/(H-695);
   const dx=Math.sin(t*.94+y*.067)*(.9+3.8*depth)+Math.sin(t*2.08+y*.123)*1.65;
   const dy=Math.sin(t*1.75+y*.083)*(0.4+1.7*depth);
   ctx.globalAlpha=Math.min(.87,(y-695)/32);
   ctx.drawImage(img,0,Math.max(694,Math.min(H-4,y+dy)),W,3.4,dx,y,W,3.6);
 }
 // Short, broken moon/sodium reflections shimmer within the source's water column.
 ctx.globalCompositeOperation='screen';
 const columns=[{x:78,y:704,w:24,c:'255,209,136'},{x:975,y:700,w:86,c:'178,215,255'},{x:1187,y:706,w:45,c:'255,209,140'},{x:1377,y:720,w:50,c:'255,204,129'}];
 for(let k=0;k<columns.length;k++){
  const a=columns[k];
  for(let i=0;i<17;i++){
   const phase=i*1.71+k*2.8, y=a.y+i*12+Math.sin(t*1.7+phase)*2.1;
   const spread=(y-a.y)*.18, x=a.x+Math.sin(t*.82+phase)*spread, len=a.w*(.3+.45*Math.sin(phase+t*.95+i*.24)**2)+spread;
   const alpha=(.05+.30*Math.pow(.5+.5*Math.sin(t*2.3+phase),3))*(.9-i*.035);
   ctx.globalAlpha=1;
   const g=ctx.createLinearGradient(x-len/2,y,x+len/2,y);
   g.addColorStop(0,'rgba('+a.c+',0)');g.addColorStop(.5,'rgba('+a.c+','+alpha+')');g.addColorStop(1,'rgba('+a.c+',0)');
   ctx.strokeStyle=g;ctx.lineWidth=1.3+(i%3)*.45;ctx.beginPath();ctx.moveTo(x-len/2,y);ctx.lineTo(x+len/2,y);ctx.stroke();
  }
 }
 ctx.restore();
}
function fog(t){
 // Small moving fog ribbons track the lower canyon and the valley's natural mist.
 const banks=[
  [120,667,270,20,.25,0], [440,659,270,23,.18,1.3],
  [690,628,230,23,.27,2.9], [820,561,165,16,.22,4.1],
  [1002,570,116,16,.18,1.1], [957,650,150,12,.21,5.1]
 ];
 ctx.save();ctx.globalCompositeOperation='screen';
 for(const [x,y,rx,ry,alpha,phase] of banks){
  const drift=Math.sin(t*.30+phase)*(52+rx*.12),rise=Math.sin(t*.55+phase)*5;
  ctx.save();ctx.translate(x+drift,y+rise);ctx.rotate(-.045+Math.sin(t*.1+phase)*.025);ctx.scale(rx,ry);
  const g=ctx.createRadialGradient(-.18,0,0,0,0,1);
  const a=alpha*(.65+.35*Math.sin(t*.64+phase)**2);
  g.addColorStop(0,'rgba(178,211,255,'+a+')');g.addColorStop(.49,'rgba(154,193,245,'+(a*.61)+')');g.addColorStop(1,'rgba(131,173,245,0)');
  ctx.fillStyle=g;ctx.fillRect(-1,-1,2,2);ctx.restore();
 }
 ctx.restore();
}
function lamps(t){
 // Glow expressly anchored to already painted windows, the lighthouse and the tower bell.
 const lamps=[[78,620,13],[1120,236,7],[1197,170,7],[1386,178,28],[1358,440,18],[1357,569,16],[1120,661,11],[1628,766,17],[1440,646,10],[735,425,7],[950,609,6],[1051,553,8]];
 ctx.save();ctx.globalCompositeOperation='screen';
 for(let i=0;i<lamps.length;i++){
  const [x,y,r]=lamps[i],a=.16+.24*Math.pow(.5+.5*Math.sin(t*1.45+i*1.91),2);
  const g=ctx.createRadialGradient(x,y,0,x,y,r*2.1);
  g.addColorStop(0,'rgba(255,207,126,'+a+')');g.addColorStop(.28,'rgba(255,185,94,'+(a*.53)+')');g.addColorStop(1,'rgba(255,176,81,0)');
  ctx.fillStyle=g;ctx.beginPath();ctx.arc(x,y,r*2.1,0,tau);ctx.fill();
 }
 ctx.restore();
}
function draw(t){
 if(!viewW||!viewH)return;
 ctx.setTransform(dpr,0,0,dpr,0,0);ctx.clearRect(0,0,viewW,viewH);
 ctx.translate(ox,oy);ctx.scale(ratio,ratio);
 imagePass(t);fog(t);lamps(t);
}
function tick(now){
 frame=0;
 if(!running()||!ready){last=0;return}
 if(!last)last=now;
 const dt=Math.min(60,now-last);last=now;
 // A moderate 25fps drawing budget avoids consuming resources for a cosmetic layer.
 if(!tick.prev||now-tick.prev>=36){elapsed+= (now-(tick.prev||now))/1000;tick.prev=now;draw(elapsed)}
 frame=requestAnimationFrame(tick);
}
function sync(){
 const active=running();document.body.classList.toggle('harbor-suspended',document.hidden);
 if(!active){if(frame)cancelAnimationFrame(frame);frame=0;last=0;tick.prev=0}
 else if(ready&&!frame){tick.prev=0;frame=requestAnimationFrame(tick)}
}
img.onload=()=>{ready=true;resize();sync();host.dataset.waterReady='true'};
img.src=canvas.dataset.source;
new MutationObserver(sync).observe(document.body,{attributes:true,attributeFilter:['data-motion']});
document.addEventListener('visibilitychange',sync);window.addEventListener('resize',resize,{passive:true});
})();
