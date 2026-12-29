(() => {
  "use strict";
  const c = 299792.458; // km/s
  const year = 365.25 * 86400;
  const series = [
    {zh:"地球 ↔ 月球",en:"Earth ↔ Moon",km:384400},
    {zh:"地球 ↔ 火星（近）",en:"Earth ↔ Mars, near",km:54600000},
    {zh:"太阳 ↔ 地球",en:"Sun ↔ Earth",km:149597870.7},
    {zh:"地球 ↔ 火星（远）",en:"Earth ↔ Mars, far",km:400200000},
    {zh:"地球 ↔ 海王星",en:"Earth ↔ Neptune",km:4500000000},
    {zh:"地球 ↔ 比邻星",en:"Earth ↔ Proxima",km:4.24*year*c}
  ];
  const $=id=>document.getElementById(id);
  let selected=0;
  const doc=document.documentElement;
  const fmt=t=>{
    if(t<60)return t.toFixed(2)+" s";
    if(t<3600){const sec=Math.round(t);return Math.floor(sec/60)+" min "+sec%60+" s";}
    if(t<86400){const min=Math.round(t/60);return Math.floor(min/60)+" h "+min%60+" min";}
    return (t/year).toFixed(2)+(doc.lang==="en"?" yr":" 年");
  };
  const buttons=series.map((item,index)=>{
    const b=document.createElement("button");
    b.type="button";
    b.className="light-row";
    b.dataset.index=String(index);
    b.setAttribute("aria-pressed",String(index===selected));
    const zh=document.createElement("span");zh.lang="zh-CN";zh.textContent=item.zh;
    const en=document.createElement("span");en.lang="en";en.textContent=item.en;
    const label=document.createElement("span");label.append(zh,en);
    const time=document.createElement("span");time.className="time";
    const track=document.createElement("span");track.className="light-track";track.setAttribute("aria-hidden","true");
    // Domain = 1 second to 10^8.2 seconds, final point just below the edge.
    // Axis labels use integer decades 0, 2, 4, 6, 8, with 0.2 decades of padding.
    track.style.setProperty("--position",(Math.log10(item.km/c)/8.2*100)+"%");
    b.append(label,time,track);
    b.addEventListener("click",()=>{selected=index;render()});
    $("light-rows").append(b);
    return {b,time};
  });
  function render(){
    const item=series[selected];
    buttons.forEach(({b,time},index)=>{b.setAttribute("aria-pressed",String(index===selected));time.textContent=fmt(series[index].km/c)});
    $("distance-value").textContent=(selected===5?"≈ 4.01 × 10¹³":new Intl.NumberFormat(doc.lang,{maximumFractionDigits:0}).format(Math.round(item.km)))+" km";
    $("one-way").textContent=fmt(item.km/c);$("round-trip").textContent=fmt(2*item.km/c);
    const mars=Number($("mars-distance").value);
    $("mars-value").textContent=mars.toFixed(1);
    $("mars-one").textContent=fmt(mars*1e6/c);$("mars-two").textContent=fmt(2*mars*1e6/c);
  }
  function language(lang){
    doc.lang=lang;
    $("language").textContent=lang==="en"?"中文":"English";
    $("language").setAttribute("aria-label",lang==="en"?"Switch to Chinese":"切换为英文");
    try{localStorage.setItem("light-year.language",lang)}catch(_){}
    render();
  }
  let saved;
  try{saved=localStorage.getItem("light-year.language")}catch(_){}
  language(saved==="en"?"en":"zh-CN");
  $("language").addEventListener("click",()=>language(doc.lang==="en"?"zh-CN":"en"));
  $("mars-distance").addEventListener("input",render);
})();
