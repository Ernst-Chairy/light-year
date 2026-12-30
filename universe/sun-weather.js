// Constant speed, one AU. A teaching comparison, not a forecast.
(() => {
  "use strict";
  const $=id=>document.getElementById(id);
  const speed=$("sun-speed");
  if(!speed)return;
  const distance=149597870.7, c=299792.458, minute=60, day=86400;
  const logPosition=seconds=>100*(Math.log(seconds/minute)/Math.log(7*day/minute));
  function update(){
    const v=Number(speed.value);
    if(!Number.isFinite(v)||v<300||v>800)return;
    const light=distance/c,wind=distance/v;
    $("sun-speed-value").textContent=v+" km/s";
    $("sun-light").textContent=(light/60).toFixed(2)+" min";
    $("sun-wind").textContent=(wind/day).toFixed(2)+" d";
    $("sun-hours").textContent=(wind/3600).toFixed(2)+" h";
    $("sun-ratio").textContent=Math.round(c/v)+"×";
    $("sun-light-bar").style.width=logPosition(light).toFixed(2)+"%";
    $("sun-wind-bar").style.width=logPosition(wind).toFixed(2)+"%";
    for(const button of document.querySelectorAll("[data-sun-speed]"))button.setAttribute("aria-pressed",String(Number(button.dataset.sunSpeed)===v));
    const english=document.documentElement.lang==="en";
    speed.setAttribute("aria-label",english?"Assumed solar-wind speed in kilometres per second":"假定太阳风速度，千米每秒");
    document.querySelector(".sun-log-chart").setAttribute("aria-label",english?
      "Logarithmic comparison: light "+(light/60).toFixed(2)+" minutes, solar wind "+(wind/day).toFixed(2)+" days.":
      "对数时间比较：光 "+(light/60).toFixed(2)+" 分钟，太阳风 "+(wind/day).toFixed(2)+" 天。");
  }
  speed.addEventListener("input",update);
  document.querySelectorAll("[data-sun-speed]").forEach(button=>button.addEventListener("click",()=>{speed.value=button.dataset.sunSpeed;update()}));
  $("language").addEventListener("click",update);
  update();
})();
