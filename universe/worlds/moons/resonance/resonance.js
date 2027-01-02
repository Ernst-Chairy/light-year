/* A transparent circular schematic, not a dynamical orbital integrator or ephemeris. */
(() => {
 "use strict";
 const $=id=>document.getElementById(id),root=$("resonance");if(!root)return;
 const rows=[...root.querySelectorAll("[data-res-moon]")],periods=Object.fromEntries(rows.map(r=>[r.dataset.resMoon,{a:Number(r.dataset.a),p:Number(r.dataset.period),phase:Number(r.dataset.phase)}]));
 const time=$("res-time"), model=$("res-model"), play=$("res-play"), reset=$("res-reset"), one=$("res-one");
 const reduced=matchMedia("(prefers-reduced-motion: reduce)"),ideal={io:4,europa:2,ganymede:1};
 const ref=periods.ganymede.p;
 let running=false,raf=0,last=0,elapsed=0;
 const lang=(z,e)=>document.documentElement.lang.startsWith("zh")?z:e;
 const wrap=n=>((n%360)+360)%360;
 const ft=(x,n)=>x.toFixed(n);
 function render(){
  const n=Math.min(2,Math.max(0,Number(time.value)/100));
  $("res-turns").textContent=ft(n,2);$("res-days").textContent=ft(n*ref,2);
  for(const [id,item] of Object.entries(periods)){
   const turns=model.value==="ideal"&&id in ideal?n*ideal[id]:n*ref/item.p;
   const angle=wrap(item.phase+turns*360)*Math.PI/180,r=206*item.a/periods.callisto.a;
   root.querySelector('[data-orbit="'+id+'"]').setAttribute("r",ft(r,3));
   $( "res-"+id).setAttribute("transform","translate("+ft(250+r*Math.cos(angle),3)+" "+ft(250-r*Math.sin(angle),3)+")");
   $("res-count-"+id).textContent=ft(turns,3);
  }
  time.setAttribute("aria-valuetext",lang(ft(n,2)+" 木卫三圈数；"+ft(n*ref,2)+" 地球日",ft(n,2)+" Ganymede turns; "+ft(n*ref,2)+" Earth days"));
  for(const opt of model.options)opt.textContent=lang(opt.dataset.zh,opt.dataset.en);
  $("res-title").textContent=lang("木星四颗伽利略卫星的圆轨道教学示意","Four Galilean moons orbiting Jupiter, schematic");
  $("res-desc").textContent=lang("半长轴线性比例；天体尺寸夸大，初始相位为示意。","Orbital radii scale with semimajor axes; markers enlarged; illustrative initial phases.");
  play.querySelector('[lang="en"]').textContent=running?"Pause":"Play";
  play.querySelector('[lang="zh-CN"]').textContent=running?"暂停":"播放";
 }
 function stop(){running=false;cancelAnimationFrame(raf);raf=0;last=0;play.setAttribute("aria-pressed","false");render();}
 function tick(t){
  if(!running)return;
  if(last)elapsed+=Math.min(100,t-last)/1000;last=t;
  time.value=String(Math.min(200,Math.floor(elapsed*25)));render(); // one reference orbit per four real seconds
  if(Number(time.value)>=200){stop();return}raf=requestAnimationFrame(tick);
 }
 function motion(){if(reduced.matches)stop();play.disabled=reduced.matches;}
 time.disabled=model.disabled=reset.disabled=one.disabled=false;
 play.addEventListener("click",()=>{
  if(running){stop();return}if(reduced.matches)return;
  if(Number(time.value)>=200)time.value="0";
  elapsed=Number(time.value)/25;last=0;running=true;play.setAttribute("aria-pressed","true");render();raf=requestAnimationFrame(tick);
 });
 time.addEventListener("input",()=>{stop();render()});
 model.addEventListener("change",()=>{stop();render()});
 reset.addEventListener("click",()=>{time.value="0";stop()});
 one.addEventListener("click",()=>{time.value="100";stop()});
 reduced.addEventListener("change",motion);
 document.addEventListener("visibilitychange",()=>{if(document.hidden)stop()});
 addEventListener("pagehide",stop);
 new MutationObserver(render).observe(document.documentElement,{attributes:true,attributeFilter:["lang"]});
 motion();render();
})();
