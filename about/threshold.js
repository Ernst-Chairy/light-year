/* The moonlit threshold: independent fixed sea/star/lantern animation.
   Coordinates match the approved painting. Only the sea is resampled. */
(()=>{
'use strict';
const host=document.querySelector('.about-nightscape'), canvas=document.getElementById('about-sea'), button=document.getElementById('about-motion');
if(!host||!canvas||!button)return;
const ctx=canvas.getContext('2d');if(!ctx)return;
const img=host.querySelector('img'), motion=matchMedia('(prefers-reduced-motion: reduce)');
const W=1672,H=941,tau=Math.PI*2, zh=document.documentElement.lang.startsWith('zh');
let viewW=0,viewH=0,dpr=1,scale=1,ox=0,oy=0,t=0,prev=0,frame=0,ready=false,paused=motion.matches,choice=false;
function syncButton(){button.setAttribute('aria-pressed',String(paused));button.querySelector('.motion-glyph').textContent=paused?'▶':'Ⅱ';button.querySelector('.motion-label').textContent=paused?(zh?'恢复夜色':'Resume night'):(zh?'暂停夜色':'Pause night');host.dataset.motion=paused?'paused':'playing'}
function resize(){
  dpr=Math.min(1.5,devicePixelRatio||1);viewW=host.clientWidth;viewH=host.clientHeight;
  canvas.width=Math.round(viewW*dpr);canvas.height=Math.round(viewH*dpr);
  scale=Math.max(viewW/W,viewH/H);ox=(viewW-W*scale)*(viewW<=viewH?.53:.5);oy=(viewH-H*scale)*.5;
  if(ready)draw(t);
}
function sea(t){
  ctx.save();ctx.beginPath();ctx.moveTo(0,650);ctx.lineTo(1255,650);ctx.lineTo(1275,682);ctx.lineTo(1190,748);ctx.lineTo(1070,789);ctx.lineTo(716,870);ctx.lineTo(388,941);ctx.lineTo(0,941);ctx.closePath();ctx.clip();
  // Distort source pixels gently in thin horizontal waves, maintaining texture and perspective.
  for(let y=650;y<H;y+=3){
    const d=(y-650)/(H-650), dx=Math.sin(t*1.15+y*.067)*(1.5+5.2*d)+Math.sin(t*2.05+y*.131)*1.6,dy=Math.sin(t*1.76+y*.083)*(.5+2*d);
    ctx.globalAlpha=Math.min(.92,(y-650)/23);
    ctx.drawImage(img,0,Math.min(H-4,Math.max(650,y+dy)),W,3.5,dx,y,W,3.6);
  }
  ctx.globalAlpha=1;ctx.globalCompositeOperation='screen';
  for(let i=0;i<29;i++){
    const ph=i*2.73,y=652+i*7.9+Math.sin(t*1.43+ph)*1.7,spread=(y-650)*.48;
    const x=788+Math.sin(t*.77+ph)*spread,len=18+spread*.4+Math.sin(ph+t*.9)**2*38;
    const a=(.10+.30*Math.pow(.5+.5*Math.sin(t*2.1+ph),3))*(1-i*.02);
    const g=ctx.createLinearGradient(x-len/2,y,x+len/2,y);
    g.addColorStop(0,'rgba(199,222,255,0)');g.addColorStop(.5,'rgba(211,231,255,'+a+')');g.addColorStop(1,'rgba(199,222,255,0)');
    ctx.strokeStyle=g;ctx.lineWidth=.9+i*.055;ctx.beginPath();ctx.moveTo(x-len/2,y);ctx.lineTo(x+len/2,y);ctx.stroke();
  }
  ctx.restore();
}
function sky(t){
  const stars=[[86,47,7],[229,89,5],[289,302,4.5],[526,104,4],[683,106,6],[774,168,4],[800,58,6],[876,104,5],[917,151,6],[1043,158,7],[1057,207,5],[1154,330,6],[627,208,4],[774,330,4],[1055,408,4],[357,93,4]];
  ctx.save();ctx.globalCompositeOperation='screen';
  for(let i=0;i<stars.length;i++){
    const [x,y,r]=stars[i],a=.05+.47*Math.pow(.5+.5*Math.sin(t*(.7+i%3*.21)+i*2.13),3);
    const g=ctx.createRadialGradient(x,y,0,x,y,r);
    g.addColorStop(0,'rgba(225,238,255,'+a+')');g.addColorStop(.28,'rgba(186,214,255,'+(a*.48)+')');g.addColorStop(1,'rgba(170,208,255,0)');
    ctx.fillStyle=g;ctx.fillRect(x-r,y-r,r*2,r*2);
  }
  // Each pass is isolated in time; no perpetual barrage of shooting stars.
  const phase=(t+2)%13;
  if(phase>2.9&&phase<4.25){
    const p=(phase-2.9)/1.35,x=1120-p*420,y=105+p*172,len=93+30*Math.sin(p*Math.PI),a=Math.sin(Math.PI*p);
    const g=ctx.createLinearGradient(x+len,y-len*.41,x,y);
    g.addColorStop(0,'rgba(218,231,255,0)');g.addColorStop(.78,'rgba(218,231,255,'+(a*.45)+')');g.addColorStop(1,'rgba(255,235,198,'+a+')');
    ctx.strokeStyle=g;ctx.lineWidth=1.7;ctx.beginPath();ctx.moveTo(x+len,y-len*.41);ctx.lineTo(x,y);ctx.stroke();
    const h=ctx.createRadialGradient(x,y,0,x,y,5);h.addColorStop(0,'rgba(255,242,213,'+a+')');h.addColorStop(1,'rgba(255,242,213,0)');ctx.fillStyle=h;ctx.fillRect(x-5,y-5,10,10);
  }
  // Candle and reflected warmth are registered to the actual painting.
  const a=.10+.14*Math.sin(t*1.68)**2+.09*Math.sin(t*3.71)**2;
  for(const [x,y,r,b] of [[1568,650,92,a],[1596,643,171,a*.35],[1534,750,85,a*.22]]){
    const g=ctx.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,'rgba(255,191,96,'+b+')');g.addColorStop(1,'rgba(255,184,88,0)');ctx.fillStyle=g;ctx.fillRect(x-r,y-r,r*2,r*2);
  }
  ctx.restore();
}
function draw(t){if(!viewW||!viewH)return;ctx.setTransform(dpr,0,0,dpr,0,0);ctx.clearRect(0,0,viewW,viewH);ctx.translate(ox,oy);ctx.scale(scale,scale);sea(t);sky(t);}
function tick(now){frame=0;if(paused||document.hidden||!ready){prev=0;return}if(!prev)prev=now;if(now-prev>=36){t+=Math.min(120,now-prev)/1000;prev=now;draw(t)}frame=requestAnimationFrame(tick)}
function sync(){syncButton();if(paused||document.hidden){if(frame)cancelAnimationFrame(frame);frame=0;prev=0}else if(ready&&!frame){prev=0;frame=requestAnimationFrame(tick)}}
button.addEventListener('click',()=>{choice=true;paused=!paused;sync()});
motion.addEventListener('change',e=>{if(!choice){paused=e.matches;sync()}});
document.addEventListener('visibilitychange',sync);window.addEventListener('resize',resize,{passive:true});
img.decode().then(()=>{ready=true;resize();if(paused)ctx.clearRect(0,0,canvas.width/dpr,canvas.height/dpr);host.dataset.ready='true';button.hidden=false;sync()}).catch(()=>{});
})();
