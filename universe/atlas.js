(() => {
  "use strict";
  const doc = document.documentElement;
  const toggle = document.getElementById("language");
  const readLanguage = () => { try { return localStorage.getItem("light-year.language"); } catch (_) { return null; } };
  const changeLanguage = lang => { doc.lang = lang; toggle.textContent = lang === "en" ? "中文" : "English"; toggle.setAttribute("aria-label", lang === "en" ? "Switch to Chinese" : "切换为英文"); try {localStorage.setItem("light-year.language",lang);} catch (_) {} };
  changeLanguage(readLanguage() === "en" ? "en" : "zh-CN");
  toggle.addEventListener("click", () => changeLanguage(doc.lang === "en" ? "zh-CN" : "en"));
  let planetFilter = "all", rocketFilter = "all";
  const query = document.getElementById("planet-search");
  const worldCards = [...document.querySelectorAll(".world-card")];
  const rocketCards = [...document.querySelectorAll(".rocket")];
  const setState = (selector,active) => document.querySelectorAll(selector).forEach(b => { const selected = b.dataset.filter === active; b.classList.toggle("active", selected); b.setAttribute("aria-pressed", String(selected)); });
  const showPlanets = () => {
    const term = query.value.trim().toLowerCase();
    let matches = 0;
    worldCards.forEach(card => { const show = (planetFilter === "all" || card.dataset.group === planetFilter) && card.dataset.search.toLowerCase().includes(term); card.hidden = !show; if (show) matches++; });
    document.getElementById("planet-empty").hidden = matches > 0;
    setState(".planet-filter",planetFilter);
  };
  document.querySelectorAll(".planet-filter").forEach(b => b.addEventListener("click", () => {planetFilter=b.dataset.filter; showPlanets();}));
  query.addEventListener("input",showPlanets);
  const rocketQuery=document.getElementById("rocket-search");
  const showRockets=()=>{const term=rocketQuery.value.trim().toLowerCase();let n=0;rocketCards.forEach(card=>{const match=(rocketFilter==="all"||card.dataset.status===rocketFilter)&&card.textContent.toLowerCase().includes(term);card.hidden=!match;if(match)n++;});setState(".rocket-filter",rocketFilter);document.getElementById("rocket-empty").hidden=n>0;};
  document.querySelectorAll(".rocket-filter").forEach(b=>b.addEventListener("click",()=>{rocketFilter=b.dataset.filter;showRockets();}));
  rocketQuery.addEventListener("input",showRockets);
  function revealHash() { const target = worldCards.find(c => "#" + c.id === location.hash); if (target && target.hidden) { planetFilter="all";query.value="";showPlanets(); target.scrollIntoView(); } }
  window.addEventListener("hashchange", revealHash);
})();
(() => {
"use strict";
const $=s=>document.querySelector(s);
const data=[{"id":"mercury","zh":"水星","en":"Mercury","diameter":4879,"au":0.387,"year":0.241,"gravity":0.38,"color":"#b7a89b"},{"id":"venus","zh":"金星","en":"Venus","diameter":12104,"au":0.723,"year":0.615,"gravity":0.9,"color":"#e2ae64"},{"id":"earth","zh":"地球","en":"Earth","diameter":12742,"au":1,"year":1,"gravity":1,"color":"#69b0de"},{"id":"mars","zh":"火星","en":"Mars","diameter":6779,"au":1.524,"year":1.881,"gravity":0.38,"color":"#d67e52"},{"id":"jupiter","zh":"木星","en":"Jupiter","diameter":139820,"au":5.203,"year":11.86,"gravity":2.53,"color":"#d4a883"},{"id":"saturn","zh":"土星","en":"Saturn","diameter":116460,"au":9.537,"year":29.46,"gravity":1.07,"color":"#e3c694"},{"id":"uranus","zh":"天王星","en":"Uranus","diameter":50724,"au":19.19,"year":84.01,"gravity":0.89,"color":"#83cbd0"},{"id":"neptune","zh":"海王星","en":"Neptune","diameter":49244,"au":30.07,"year":164.8,"gravity":1.14,"color":"#6893d6"}];
const byId=Object.fromEntries(data.map(p=>[p.id,p]));
const selects=[$("#compare-a"),$("#compare-b")];
function fmt(v,d=3){return Number(v.toFixed(d)).toLocaleString("en-US",{maximumFractionDigits:d});}
function name(p){return document.documentElement.lang==="en"?p.en:p.zh;}
function compare(){const worlds=selects.map(s=>byId[s.value]);const max=Math.max(...worlds.map(p=>p.diameter));const labels=[];
 worlds.forEach((p,i)=>{const suffix=i===0?"a":"b";const val={diameter:p.diameter,au:p.au,year:p.year,gravity:p.gravity,light:p.au*8.3167,flux:1/p.au**2};for(const [key,value] of Object.entries(val))$("#compare-"+key+"-"+suffix).textContent=fmt(value,key==="flux"?5:3);
 $("#compare-name-"+suffix).textContent=name(p);$("#compare-head-"+suffix).textContent=name(p);
 $("#compare-disk-label-"+suffix).textContent=fmt(p.diameter,0)+" km";
 const disk=$("#compare-disk-"+suffix);disk.style.setProperty("--screen",(p.diameter/max*30)+"vw");disk.style.setProperty("--px",(p.diameter/max*200)+"px");disk.style.setProperty("--surface",p.color);labels.push(name(p)+" "+fmt(p.diameter,0)+" km");
 });$("#compare-visual").setAttribute("aria-label",labels.join(" / "));
 selects.forEach(s=>Array.from(s.options).forEach(o=>{o.textContent=document.documentElement.lang==="en"?o.dataset.en:o.dataset.zh;}));
}
selects.forEach(s=>s.addEventListener("change",compare));$("#language").addEventListener("click",compare);compare();
function bindFilter(buttons,cards,key){const bs=[...document.querySelectorAll(buttons)],cs=[...document.querySelectorAll(cards)];
bs.forEach(b=>b.addEventListener("click",()=>{const active=b.dataset[key[0]];bs.forEach(x=>{const on=x===b;x.classList.toggle("active",on);x.setAttribute("aria-pressed",String(on));});cs.forEach(c=>{c.hidden=active!=="all"&&c.dataset[key[1]]!==active;});}));}
bindFilter(".moon-filter",".satellite-card",["moon","primary"]);
bindFilter(".mission-filter","#missions .mission",["mission","missionStatus"]);
bindFilter(".history-filter",".history-entry",["history","destination"]);
})();
