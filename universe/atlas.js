/* BEGIN shared language preference (generated) */
/* Shared language preference. Bundled into each public controller by scripts/sync_language.py. */
(() => {
  'use strict';
  const key = 'light-year.language', cookie = 'ly_language';
  const valid = value => value === 'en' || value === 'zh-CN';
  const onPublicHost = () => {
    const host = globalThis.location?.hostname?.toLowerCase() || '';
    return globalThis.location?.protocol === 'https:' &&
      (host === 'light-year.space' || host.endsWith('.light-year.space'));
  };
  function deviceLanguage() {
    const primary = globalThis.navigator?.languages?.[0] || globalThis.navigator?.language || '';
    return /^zh(?:[-_]|$)/i.test(primary) ? 'zh-CN' : 'en';
  }
  function read() {
    // Domain preference exists only after deliberate language selection or entry into a legacy room.
    try {
      const stored = (document.cookie || '').split(';').map(part => part.trim())
        .find(part => part.startsWith(cookie + '='));
      const value = stored?.slice(cookie.length + 1);
      if (onPublicHost() && valid(value)) return value;
    } catch {}
    // Preserve previous per-origin preferences, and support disabled cookies.
    try {
      const value = localStorage.getItem(key);
      if (valid(value)) return value;
    } catch {}
    return deviceLanguage();
  }
  function remember(value) {
    if (!valid(value)) return;
    try {
      if (onPublicHost()) document.cookie =
        cookie + '=' + value + '; Domain=light-year.space; Path=/; Max-Age=31536000; SameSite=Lax; Secure';
    } catch {}
    try { localStorage.setItem(key, value); } catch {}
  }
  // A native edition must carry its language into older bilingual pages.
  // Visiting an edition URL alone never changes the stored preference.
  // Captured navigation also keeps legacy "back to room" links in that language.
  if (!globalThis.LightYearLanguage && globalThis.document?.addEventListener) {
    const rooms = new Set(['learn','career','universe','epoch','blog','explore','projects']);
    const hosts = new Set([...rooms,'journal','atlas','finance','market']);
    document.addEventListener('click', event => {
      const anchor = event.target?.closest?.('a[href]');
      if (!anchor || anchor.hasAttribute('download')) return;
      const raw = anchor.getAttribute('href');
      if (!raw || raw.startsWith('#')) return;
      const url = new URL(anchor.href, location.href);
      const publicHost = url.protocol === 'https:' && (url.hostname === 'light-year.space' || url.hostname.endsWith('.light-year.space'));
      if (url.origin !== location.origin && !publicHost) return;
      if (!['http:','https:'].includes(url.protocol)) return;
      const lang = /^zh/i.test(document.documentElement.lang) ? 'zh-CN' : 'en';
      const path = url.pathname;
      const room = path.match(/^\/([^/]+)\/$/)?.[1];
      const host = url.hostname.split('.')[0];
      const roomRoot = path === '/' || (room && rooms.has(room)) || path === '/about/';
      const nativeRoot = roomRoot || /^\/(?:zh\/|zh\/about\/|(?:learn|career|universe|epoch|blog|explore|projects)\/zh\/)$/.test(path);
      if (lang === 'zh-CN' && roomRoot) {
        // About lives under /zh/about/; independent rooms use /room/zh/.
        url.pathname = path === '/about/' ? '/zh/about/' : path + 'zh/';
        anchor.href = url.href;
      }
      const fromNative = document.body?.dataset?.gateway || document.body?.dataset?.edition;
      const routeRoom = path.match(/^\/([^/]+)\//)?.[1];
      if (fromNative && !nativeRoot && path.endsWith('/') &&
          (['learn','career','universe','epoch','blog','explore','orrery','harbor','postcards'].includes(routeRoom) ||
           (publicHost && hosts.has(host) && ['learn','career','universe','epoch','journal','explore'].includes(host)))) {
        remember(lang);
      }
    }, true);
  }
  globalThis.LightYearLanguage = Object.freeze({read, remember, deviceLanguage});
})();
/* END shared language preference (generated) */
(() => {
  "use strict";
  const doc = document.documentElement;
  const toggle = document.getElementById("language");
  const readLanguage = () => document.body.dataset.gateway ? doc.lang : LightYearLanguage.read();
  const changeLanguage = lang => { doc.lang = lang; toggle.textContent = lang === "en" ? "中文" : "English"; toggle.setAttribute("aria-label", lang === "en" ? "Switch to Chinese" : "切换为英文");  };
  changeLanguage(readLanguage() === "en" ? "en" : "zh-CN");
  toggle.addEventListener("click", () => { const next=doc.lang === "en" ? "zh-CN" : "en";LightYearLanguage.remember(next);changeLanguage(next); });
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
  if(query)query.addEventListener("input",showPlanets);
  const rocketQuery=document.getElementById("rocket-search");
  const showRockets=()=>{const term=rocketQuery.value.trim().toLowerCase();let n=0;rocketCards.forEach(card=>{const match=(rocketFilter==="all"||card.dataset.status===rocketFilter)&&card.textContent.toLowerCase().includes(term);card.hidden=!match;if(match)n++;});setState(".rocket-filter",rocketFilter);document.getElementById("rocket-empty").hidden=n>0;};
  document.querySelectorAll(".rocket-filter").forEach(b=>b.addEventListener("click",()=>{rocketFilter=b.dataset.filter;showRockets();}));
  if(rocketQuery)rocketQuery.addEventListener("input",showRockets);
  function revealHash() { const target = worldCards.find(c => "#" + c.id === location.hash); if (query && target && target.hidden) { planetFilter="all";query.value="";showPlanets(); target.scrollIntoView(); } }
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
if(selects.every(Boolean)){selects.forEach(s=>s.addEventListener("change",compare));$("#language").addEventListener("click",compare);compare();}
function bindFilter(buttons,cards,key){const bs=[...document.querySelectorAll(buttons)],cs=[...document.querySelectorAll(cards)];
bs.forEach(b=>b.addEventListener("click",()=>{const active=b.dataset[key[0]];bs.forEach(x=>{const on=x===b;x.classList.toggle("active",on);x.setAttribute("aria-pressed",String(on));});cs.forEach(c=>{c.hidden=active!=="all"&&c.dataset[key[1]]!==active;});}));}
bindFilter(".moon-filter",".satellite-card",["moon","primary"]);
bindFilter(".mission-filter","#missions .mission",["mission","missionStatus"]);
bindFilter(".history-filter",".history-entry",["history","destination"]);
})();

// Surface-environment graphic. Values are read from the source-labelled table,
// so the graph and accessible reference cannot silently diverge.
(() => {
  "use strict";
  const panel = document.getElementById("environments");
  if (!panel) return;
  const get = id => document.getElementById(id);
  const modes = [...panel.querySelectorAll(".habitat-metric")];
  const rows = [...get("habitat-data").querySelectorAll("tbody tr")];
  const details = [...panel.querySelectorAll(".habitat-detail")];
  const lang = () => document.documentElement.lang === "en" ? "en" : "zh-CN";
  const t = (zh,en) => lang() === "en" ? en : zh;
  const human = n => (n < 0 ? "−" : "") + Math.abs(n).toLocaleString("en-US", {maximumFractionDigits:3});
  const charts = {
    pressure: {ticks:[0.1,1,10,100,1000,10000], coords:n => (Math.log10(n)+1)*20,
      title:["表面气压 · kPa · 对数刻度","Surface pressure · kPa · logarithmic scale"],
      note:["每一等距刻度线对应十倍压力。月球外逸层不能用零值或假定的气压标点。地球标准海平面约 101.3 kPa；实际气压随地点而变。","Equal spacing represents a tenfold pressure change. The lunar exosphere is not plotted as zero or as an assumed pressure. Earth’s standard sea-level pressure is about 101.3 kPa; actual pressure varies by location."]},
    gravity:{ticks:[0,0.25,0.5,0.75,1],coords:n=>n*100,
      title:["表面重力 · 地球 = 1 g","Surface gravity · Earth = 1 g"],
      note:["线性坐标：质量相同的物体在不同天体受到不同重力。多年部分重力环境下的人体健康仍缺乏充分实证。","Linear scale: equal masses experience different gravitational forces on different worlds. The effects of years of partial gravity on human health remain uncertain."]},
    temperature:{ticks:[-200,0,200,400,500],coords:n=>(n+200)/700*100,
      title:["地表温度 · °C","Surface temperature · °C"],
      note:["线性温度坐标。月球两端为黑暗及直射日照参考值；其他点为资料所载均值、中位数或地表代表值，并非完全相同的统计口径。","Linear temperature scale. The lunar endpoints illustrate darkness and full sunlight; other points are means, a median or surface reference values as noted—not identical statistical quantities."]}
  };
  const colors={earth:"#91cfff",moon:"#c7c9d0",mars:"#e89a76",venus:"#dfbc74",titan:"#c68ac7"};
  let selected="mars", metric="pressure";
  function el(tag,cls,text){const e=document.createElement(tag);if(cls)e.className=cls;if(text!==undefined)e.textContent=text;return e;}
  function choose(id){selected=id;
    panel.querySelectorAll(".habitat-row").forEach(row=>{
      const active=row.dataset.world===id;row.classList.toggle("chosen",active);
      row.querySelector("button").setAttribute("aria-pressed",String(active));
    });
    details.forEach(detail=>detail.hidden=detail.dataset.world!==id);
  }
  function labels(value){
    if(metric==="pressure"){if(value>=1000)return human(value/1000)+"k";return human(value);}
    return human(value);
  }
  function graph(){
    const config=charts[metric]; const target=get("habitat-graph");target.replaceChildren();
    get("habitat-metric-title").textContent=t(...config.title);
    get("habitat-scale-note").textContent=t(...config.note);
    const axis=el("div","habitat-axis");const tickTrack=el("div","habitat-axis-track");
    const unit=metric==="pressure"?"kPa":metric==="gravity"?"g":"°C";
    axis.append(el("span","habitat-axis-name",t("天体","World")),tickTrack,el("span","habitat-axis-value",unit));
    config.ticks.forEach((v,i)=>{const tick=el("span","habitat-tick",labels(v));tick.style.left=config.coords(v)+"%";if(i===0)tick.classList.add("first");if(i===config.ticks.length-1)tick.classList.add("last");tickTrack.append(tick);});
    target.append(axis);
    rows.forEach(row=>{
      const id=row.dataset.world;
      const wrapper=el("div","habitat-row");wrapper.dataset.world=id;wrapper.style.setProperty("--world",colors[id]);
      const name=row.querySelector('th [lang="'+lang()+'"]').textContent;
      const btn=el("button","habitat-world",name);btn.type="button";btn.addEventListener("click",()=>choose(id));wrapper.append(btn);
      const track=el("div","habitat-track");track.setAttribute("aria-hidden","true");
      config.ticks.forEach(v=>{const line=el("i","habitat-gridline");line.style.left=config.coords(v)+"%";track.append(line);});
      const raw=row.dataset[metric];
      let value;
      if(!raw){
        track.classList.add("no-data");value=t("近真空","Near vacuum");
      }else{
        const values=raw.split(",").map(Number);
        if(values.length===2){
          const band=el("span","habitat-range");band.style.left=config.coords(values[0])+"%";band.style.width=(config.coords(values[1])-config.coords(values[0]))+"%";track.append(band);value=values.map(human).join(" / ");
        }else{
          const point=el("span","habitat-point");point.style.left=config.coords(values[0])+"%";track.append(point);
          value=metric==="gravity"?values[0].toFixed(2):human(values[0]);if(((id==="venus"||id==="titan")&&metric==="pressure")||(id==="titan"&&metric==="temperature"))value="≈"+value;
        }
      }
      wrapper.append(track,el("span","habitat-measure",value));target.append(wrapper);
    });
    modes.forEach(button=>{const active=button.dataset.metric===metric;button.classList.toggle("active",active);button.setAttribute("aria-pressed",String(active));});
    choose(selected);
  }
  modes.forEach(button=>button.addEventListener("click",()=>{metric=button.dataset.metric;graph();}));
  get("language").addEventListener("click",graph);
  graph();
})();

// Illuminated disk / spherical surface energy accounting. No climate forecast.
(() => {
  const get = id => document.getElementById(id);
  const planet = get("energy-planet"), albedo = get("energy-albedo");
  if (!planet || !albedo) return;
  const data = Object.fromEntries([...document.querySelectorAll("#energy-data [data-planet]")].map(row => [row.dataset.planet,{s:Number(row.dataset.s),a:Number(row.dataset.a)}]));
  const sigma = 5.670374419e-8;
  const labels = {mercury:["水星","Mercury"],venus:["金星","Venus"],earth:["地球","Earth"],mars:["火星","Mars"]};
  function update() {
    const a = Number(albedo.value), incoming = data[planet.value].s/4, reflected = incoming*a, absorbed = incoming*(1-a), temp = (absorbed/sigma)**.25;
    get("energy-albedo-value").textContent = (a*100).toFixed(1)+"%";
    get("energy-in").textContent = incoming.toFixed(1)+" W/m²";
    get("energy-ref").textContent = reflected.toFixed(1)+" W/m²";
    get("energy-abs").textContent = absorbed.toFixed(1)+" W/m²";
    get("energy-temp").textContent = temp.toFixed(1)+" K";
    get("energy-celsius").textContent = (temp-273.15).toFixed(1).replace("-","−")+" °C";
    get("energy-reflected-bar").style.width = (a*100)+"%";
    get("energy-absorbed-bar").style.width = ((1-a)*100)+"%";
  }
  function restore() {albedo.value=data[planet.value].a;update()}
  function language() {const en=document.documentElement.lang==="en";for(const option of planet.options) option.textContent=labels[option.value][en?1:0]}
  planet.addEventListener("change",restore);
  albedo.addEventListener("input",update);
  get("energy-reset").addEventListener("click",restore);
  get("language").addEventListener("click",language);
  language();restore();
})();

// Idealised water mass ledger: fixed throughput, independently chosen scenario.
(() => {
  const get = id => document.getElementById(id);
  const crew = get("water-crew"), days = get("water-days"), rate = get("water-rate");
  if (!crew || !days || !rate) return;
  const n = v => v.toLocaleString("en-US", {maximumFractionDigits:1});
  function update() {
    const c = Number(crew.value), d = Number(days.value), r = Number(rate.value);
    const daily = c*4, volume = daily*d;
    get("water-crew-value").textContent = c;
    get("water-days-value").textContent = d;
    get("water-daily").textContent = n(daily)+" L/day";
    get("water-total").textContent = n(volume)+" L";
    get("water-recovered").textContent = n(volume*r/100)+" L";
    get("water-makeup").textContent = n(volume*(100-r)/100)+" L";
    get("water-recovered-bar").style.width = r+"%";
    get("water-loss-bar").style.width = (100-r)+"%";
    document.querySelectorAll("#water-data tbody tr").forEach(row => {
      row.cells[1].textContent = n(volume*(100-Number(row.dataset.rate))/100);
    });
  }
  crew.addEventListener("input", update);
  days.addEventListener("input", update);
  rate.addEventListener("change", update);
  get("water-reset").addEventListener("click", () => {crew.value=4;days.value=180;rate.value=98;update()});
  update();
})();
