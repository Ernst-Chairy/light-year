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
const $=s=>document.querySelector(s), all=s=>[...document.querySelectorAll(s)];
const get=(key,fallback)=>{try{return JSON.parse(localStorage.getItem(key))??fallback;}catch(_){return fallback;}};
const put=(key,value)=>{try{localStorage.setItem(key,JSON.stringify(value));}catch(_){}};
const weights={"frequency":10,"severity":10,"contract":10,"aggregate":10,"simulation":5,"mle":10,"fit":5,"bayes":10,"utility":5,"rating":10,"limited":5,"buhlmann":10};
const modulePaths={frequency:'models/frequency/',severity:'models/severity/',contract:'models/contract/',aggregate:'models/aggregate/',simulation:'models/simulation/',mle:'inference/mle/',fit:'inference/fit/',bayes:'inference/bayes/',utility:'ratemaking/utility/',rating:'ratemaking/rating/',limited:'credibility/limited/',buhlmann:'credibility/buhlmann/'};
const specials={normal:modulePaths.severity+'normal/#normal',prediction:modulePaths.bayes+'prediction/#prediction','rate-level':modulePaths.rating+'rate-level/#rate-level'};
const labs={'fit-lab':'fit','claim-calc':'contract','beta-calc':'bayes','cred-calc':'limited','chart-lambda':'frequency','chart-deductible':'contract','chart-normal-z':'severity','chart-successes':'bayes','chart-cred-k':'limited'};
const anchors={...specials, ...Object.fromEntries(Object.entries(labs).map(([id,key])=>[id,modulePaths[key]+'lab/#'+id])), modules:'chapters/#modules',lab:'tools/',visuals:'tools/',practice:'practice/',sprint:'revision/#sprint',references:'revision/#references',...Object.fromEntries(Object.keys(modulePaths).flatMap(key=>[[key,modulePaths[key]],['p-'+key,modulePaths[key]+'practice/#p-'+key],...[1,2,3].map(i=>['work-'+key+'-'+i,modulePaths[key]+'practice/#work-'+key+'-'+i])]))};
function oldAnchor(){
 const hash=location.hash.slice(1);
 if(!hash||document.getElementById(hash))return;
 const module=document.body.dataset.module;
 let target=anchors[hash];
 if(module&&['formulas','practice','visual','calculator'].includes(hash))target=modulePaths[module]+(hash==='visual'||hash==='calculator'?'lab':hash)+'/#'+hash;
 if(target)location.replace(new URL(target,new URL(location.hostname==="learn.light-year.space"?"/non-life/":"/learn/non-life/",location.origin)));
}
oldAnchor();
window.addEventListener("hashchange",oldAnchor);
const lang=$("#language");
function setLanguage(next){document.documentElement.lang=next;lang.textContent=next==="en"?"中文":"English";lang.setAttribute("aria-label",next==="en"?"Switch to Chinese":"切换英文");document.dispatchEvent(new Event("course-language-change"));}
setLanguage(LightYearLanguage.read());lang.addEventListener("click",()=>{const next=document.documentElement.lang==="en"?"zh-CN":"en";LightYearLanguage.remember(next);setLanguage(next);});
const checks=all(".done-check"),stored=get("light-year-learn-reviewed",[]),reviewed=new Set((Array.isArray(stored)?stored:[]).filter(id=>Object.hasOwn(weights,id)));
function reconcileReviewed(){const latest=get("light-year-learn-reviewed",null);if(Array.isArray(latest)){reviewed.clear();latest.filter(id=>Object.hasOwn(weights,id)).forEach(id=>reviewed.add(id));}}
function progress(){const pct=[...reviewed].reduce((sum,id)=>sum+weights[id],0);if($("#count"))$("#count").textContent=reviewed.size+" / "+Object.keys(weights).length;if($("#percent"))$("#percent").textContent=pct+"%";if($("#progress"))$("#progress").value=pct;checks.forEach(c=>c.checked=reviewed.has(c.dataset.id));}
checks.forEach(c=>{c.addEventListener("change",()=>{const done=c.checked;reconcileReviewed();done?reviewed.add(c.dataset.id):reviewed.delete(c.dataset.id);put("light-year-learn-reviewed",[...reviewed]);progress();});});progress();
window.addEventListener("storage",e=>{if(e.key==="light-year-learn-reviewed"){reconcileReviewed();progress();}});
$("#reset")?.addEventListener("click",()=>{reviewed.clear();put("light-year-learn-reviewed",[]);progress();});
const topics=all(".course"), search=$("#search");let active="all";
function apply(){if(!search)return;let term=search.value.trim().toLowerCase(),num=/^\d{1,3}$/.test(term)?Number(term):null,visible=0;
topics.forEach(t=>{let match=t.dataset.range?.match(/(\d{3})[–-](\d{3})|(\d{3})$/);let rangeMatch=false;if(num!==null&&match){rangeMatch=match[3]?num===Number(match[3]):num>=Number(match[1])&&num<=Number(match[2]);}let show=(active==="all"||active===t.dataset.group)&&(rangeMatch||t.dataset.search.includes(term));t.hidden=!show;if(show)visible++;});$("#empty").hidden=visible>0;all(".filter").forEach(b=>{const selected=b.dataset.filter===active;b.classList.toggle("active",selected);b.setAttribute("aria-pressed",String(selected));});}
all(".filter").forEach(b=>b.addEventListener("click",()=>{active=b.dataset.filter;apply();}));search?.addEventListener("input",apply);
function values(form, keys){return keys.map(key=>Number(form.elements.namedItem(key).value));}
function bind(form,handler){if(!form)return;form.addEventListener("submit",e=>{e.preventDefault();if(form.reportValidity())handler(form);});}
bind($("#claim-calc"),f=>{const [x,d,c,u]=values(f,["x","d","c","u"]);$("#claim-out").textContent=Math.min(c/100*Math.max(0,x-d),u).toFixed(2);});
const beta=$("#beta-calc");
if(beta){const ss=beta.elements.namedItem("s"), nn=beta.elements.namedItem("n");
function validateBeta(){const invalid=Number(ss.value)>Number(nn.value);ss.setCustomValidity(invalid?(document.documentElement.lang==="en"?"Claims must not exceed trials.":"出险数不能大于样本数。"):"");}
ss.addEventListener("input",validateBeta);nn.addEventListener("input",validateBeta);
bind(beta,f=>{validateBeta();if(!f.reportValidity())return;const [a,b,n,s]=values(f,["a","b","n","s"]);const ap=a+s,bp=b+n-s;$("#beta-out").textContent="Beta("+Number(ap.toFixed(6))+", "+Number(bp.toFixed(6))+") · "+(ap/(ap+bp)).toFixed(6);$("#predict-out").textContent=(bp*(bp+1)/((ap+bp)*(ap+bp+1))).toFixed(6);});
}
bind($("#cred-calc"),f=>{const [z,k,n,cv]=values(f,["z","k","n","cv"]);const n0=(z/(k/100))**2*(1+cv**2);$("#cred-out").textContent=n0.toFixed(2)+" ("+Math.ceil(n0)+") · "+Math.min(1,Math.sqrt(n/n0)).toFixed(6);});
})();

(() => {
"use strict";
const $=s=>document.querySelector(s), W=480,H=260,L=54,R=16,T=25,B=50, PW=W-L-R,PH=H-T-B;
const tr=(zh,en)=>document.documentElement.lang==="en"?en:zh;
const palette={gold:"#edc68c",blue:"#a4d5ed",grid:"#2a3951",muted:"#b5c5d9",shade:"#467a99"};
const safe=s=>String(s).replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;");
const fmt=(x,d=3)=>Number(x.toFixed(d)).toString();
const ticks=(a,b,n)=>Array.from({length:n+1},(_,i)=>a+(b-a)*i/n);
function graph({x0,x1,y0=0,y1,xLabel,yLabel,xTicks=ticks(x0,x1,4),yTicks=ticks(y0,y1,4),draw}){
const x=v=>L+(v-x0)/(x1-x0)*PW,y=v=>T+(1-(v-y0)/(y1-y0))*PH;
const g=yTicks.map(v=>'<line x1="'+L+'" x2="'+(W-R)+'" y1="'+y(v)+'" y2="'+y(v)+'" stroke="'+palette.grid+'"/><text x="'+(L-6)+'" y="'+(y(v)+4)+'" text-anchor="end">'+fmt(v,3)+'</text>').join("");
const xt=xTicks.map(v=>'<line x1="'+x(v)+'" x2="'+x(v)+'" y1="'+(H-B)+'" y2="'+(H-B+4)+'" stroke="'+palette.muted+'"/><text x="'+x(v)+'" y="'+(H-B+19)+'" text-anchor="middle">'+fmt(v,2)+'</text>').join("");
return '<svg viewBox="0 0 '+W+' '+H+'" xmlns="http://www.w3.org/2000/svg" aria-hidden="true"><g font-size="12" font-family="system-ui,sans-serif" fill="'+palette.muted+'">'+g+'<line x1="'+L+'" x2="'+(W-R)+'" y1="'+(H-B)+'" y2="'+(H-B)+'" stroke="'+palette.muted+'"/><line x1="'+L+'" x2="'+L+'" y1="'+T+'" y2="'+(H-B)+'" stroke="'+palette.muted+'"/>'+xt+'<text x="'+L+'" y="14">'+safe(yLabel)+'</text><text x="'+(W-R)+'" y="'+(H-7)+'" text-anchor="end">'+safe(xLabel)+'</text></g>'+draw(x,y)+'</svg>';
}
function path(points,x,y){return points.map(([a,b],i)=>(i?"L":"M")+fmt(x(a),2)+" "+fmt(y(b),2)).join(" ");}
const trace=(pts,x,y,color)=>'<path d="'+path(pts,x,y)+'" fill="none" stroke="'+color+'" stroke-width="2.7" stroke-linecap="round" stroke-linejoin="round"/>';
const line=(x1,y1,x2,y2,color=palette.gold)=>'<line x1="'+x1+'" x2="'+x2+'" y1="'+y1+'" y2="'+y2+'" stroke="'+color+'" stroke-width="1.6" stroke-dasharray="5 4"/>';
const marker=(x,y,color=palette.gold)=>'<circle cx="'+x+'" cy="'+y+'" r="4.5" fill="'+color+'" stroke="#0a1524" stroke-width="1.5"/>';
const label=(x,y,text,color=palette.muted)=>'<text x="'+x+'" y="'+y+'" font-size="12" fill="'+color+'" font-family="system-ui,sans-serif">'+safe(text)+'</text>';
const normalPDF=z=>Math.exp(-z*z/2)/Math.sqrt(2*Math.PI);
function normalCDF(z){const a=Math.abs(z),t=1/(1+.2316419*a),p=1-normalPDF(a)*t*(.31938153+t*(-.356563782+t*(1.781477937+t*(-1.821255978+t*1.330274429))));return z>=0?p:1-p;}
function betaPDF(p,a,b){let denom=1;for(let i=1;i<a;i++)denom*=i;for(let i=1;i<b;i++)denom*=i;for(let i=1;i<a+b;i++)denom/=i;return p**(a-1)*(1-p)**(b-1)/denom;}
const plots={
"lambda":v=>{let p=Math.exp(-v), probs=[p];for(let k=1;k<=24;k++)probs.push(probs[k-1]*v/k);const ymax=Math.max(...probs)*1.15;
return [graph({x0:-.5,x1:24.5,y1:ymax,xLabel:tr("k · 事故次数","k · claim count"),yLabel:"P(N=k)",xTicks:[0,4,8,12,16,20,24],draw:(x,y)=>probs.map((p,k)=>'<rect x="'+x(k-.36)+'" y="'+y(p)+'" width="'+(x(k+.36)-x(k-.36))+'" height="'+Math.max(0,y(0)-y(p))+'" fill="'+palette.blue+'" rx="1"/>').join("")+line(x(v),y(0),x(v),y(ymax),palette.gold)}),"E[N] = Var(N) = "+fmt(v)+" · P(N=0) = "+probs[0].toFixed(5)+" · Σ P(k=0…24) = "+probs.reduce((a,b)=>a+b,0).toFixed(5)];},
"deductible":d=>{const f=v=>Math.min(.8*Math.max(0,v-d),600), xp=Math.min(2000,d+750);return [graph({x0:0,x1:2000,y1:700,xLabel:tr("X · 原始损失","X · loss"),yLabel:tr("Y · 赔款","Y · payment"),xTicks:[0,500,1000,1500,2000],yTicks:[0,200,400,600],draw:(x,y)=>trace([[0,0],[d,0],[xp,f(xp)],[2000,f(2000)]],x,y,palette.gold)+line(x(d),y(0),x(d),y(700),palette.blue)+line(x(0),y(600),x(2000),y(600),palette.muted)+marker(x(1200),y(f(1200))) }),"d = "+d+" · c = 80% · u = 600 · Y(1200) = "+f(1200).toFixed(2)];},
"normal-z":z=>{const pts=ticks(-4,4,160).map(t=>[t,normalPDF(t)]),tail=[[z,0],[z,normalPDF(z)],...pts.filter(p=>p[0]>z),[4,0]];return [graph({x0:-4,x1:4,y1:.45,xLabel:"z",yLabel:tr("φ(z) · 密度","φ(z) · density"),xTicks:[-4,-2,0,2,4],yTicks:[0,.1,.2,.3,.4],draw:(x,y)=>'<path d="'+path(tail,x,y)+' Z" fill="'+palette.shade+'" opacity=".65"/>'+trace(pts,x,y,palette.gold)+line(x(z),y(0),x(z),y(normalPDF(z)),palette.blue)+marker(x(z),y(normalPDF(z)))} ),"z = "+fmt(z,1)+" · Φ(z) ≈ "+normalCDF(z).toFixed(5)+" · P(Z>z) ≈ "+(1-normalCDF(z)).toFixed(5)];},
"successes":s=>{const a=4+s,b=16-s,p=ticks(0,1,100),prior=p.map(x=>[x,betaPDF(x,4,6)]),post=p.map(x=>[x,betaPDF(x,a,b)]), ymax=Math.max(...prior.map(p=>p[1]),...post.map(p=>p[1]))*1.2;return [graph({x0:0,x1:1,y1:ymax,xLabel:tr("p · 出险概率","p · claim probability"),yLabel:tr("概率密度","density"),xTicks:[0,.25,.5,.75,1],draw:(x,y)=>trace(prior,x,y,palette.blue)+trace(post,x,y,palette.gold)+label(L+8,T+15,tr("先验 Beta(4,6)","Prior: Beta(4,6)"),palette.blue)+label(L+8,T+30,tr("后验","Posterior"),palette.gold)+line(x(a/(a+b)),y(0),x(a/(a+b)),y(ymax),palette.gold)}),tr("先验均值","Prior mean")+" = .4000 · "+tr("后验","Posterior")+" Beta("+a+","+b+") · E[p|x] = "+(a/(a+b)).toFixed(4)+" · P(0 of 2) = "+(b*(b+1)/((a+b)*(a+b+1))).toFixed(5)];},
"cred-k":n0=>{const f=n=>Math.min(1,Math.sqrt(n/n0)),pts=ticks(0,1200,120).map(n=>[n,f(n)]);return [graph({x0:0,x1:1200,y1:1.1,xLabel:tr("n · 事故次数","n · claim count"),yLabel:tr("Z · 信度","Z · credibility"),xTicks:[0,300,600,900,1200],yTicks:[0,.25,.5,.75,1],draw:(x,y)=>trace(pts,x,y,palette.gold)+line(x(n0),y(0),x(n0),y(1),palette.blue)+line(x(200),y(0),x(200),y(f(200)),palette.muted)+marker(x(200),y(f(200)))}),"n₀ = "+n0+" · Z(n=200) = "+f(200).toFixed(5)+" · Z(n≥n₀) = 1"];}
};
Object.keys(plots).forEach(id=>{const input=$("#chart-"+id), graphEl=$("#graph-"+id),stats=$("#chart-"+id+"-out"), value=$("#chart-"+id+"-value");
if(!input)return;
function update(){const v=Number(input.value),[svg,summary]=plots[id](v);value.textContent=fmt(v,1);graphEl.innerHTML=svg;stats.textContent=summary;graphEl.setAttribute("aria-label",summary);}
input.addEventListener("input",update);document.addEventListener("course-language-change",update);update();});
// Original illustrative samples. Exact two-sided p-values were independently
// checked with scipy.stats.kstest(values, 'uniform', method='exact').
const ksExamples={
  a:{values:[.12,.31,.46,.82,.92],p:.92432128,point:4},
  b:{values:[.65,.72,.78,.88,.95],p:.013795,point:1},
  c:{values:[.04,.08,.14,.29,.50],p:.0993329588,point:4}
};
const ksSample=$("#ks-sample"),ksPoint=$("#ks-point"),ksAlpha=$("#ks-alpha");
if(ksSample){
function updateKS(){
 const example=ksExamples[ksSample.value],v=example.values,n=v.length,i=Number(ksPoint.value),alpha=Number(ksAlpha.value);
 const rows=v.map((t,j)=>({i:j+1,t,left:j/n,right:(j+1)/n,plus:(j+1)/n-t,minus:t-j/n}));
 const dp=Math.max(...rows.map(r=>r.plus)),dm=Math.max(...rows.map(r=>r.minus)),d=Math.max(dp,dm),r=rows[i-1];
 const near=(a,b)=>Math.abs(a-b)<1e-9, num=x=>Math.abs(x)<1e-9?"0.00":x.toFixed(2);
 $("#ks-index").textContent=String(i);
 $("#ks-rows").replaceChildren(...rows.map(row=>{
   const tr=document.createElement("tr");if(row.i===i)tr.classList.add("selected");
   [row.i,row.t,row.left,row.right,row.plus,row.minus].forEach((value,k)=>{
     const cell=document.createElement(k===0?"th":"td");if(k===0)cell.scope="row";
     cell.textContent=k===0?String(value):num(value);
     if(k===4&&near(row.plus,dp))cell.classList.add("max-plus");
     if(k===5&&near(row.minus,dm))cell.classList.add("max-minus");
     tr.append(cell);
   });return tr;
 }));
 const stairs=[[0,0]];
 rows.forEach(row=>stairs.push([row.t,row.left],[row.t,row.right]));stairs.push([1,1]);
 const diagram=graph({x0:0,x1:1,y1:1,xLabel:"x",yLabel:tr("CDF · 分布函数","CDF"),xTicks:[0,.2,.4,.6,.8,1],yTicks:[0,.2,.4,.6,.8,1],draw:(x,y)=>
   trace([[0,0],[1,1]],x,y,"#a4d5ed")+trace(stairs,x,y,"#f1e9dc")+
   line(x(r.t),y(0),x(r.t),y(1),palette.muted)+
   '<line x1="'+(x(r.t)+3)+'" x2="'+(x(r.t)+3)+'" y1="'+y(r.t)+'" y2="'+y(r.right)+'" stroke="#eaa8ac" stroke-width="4"/>'+
   '<line x1="'+(x(r.t)-3)+'" x2="'+(x(r.t)-3)+'" y1="'+y(r.t)+'" y2="'+y(r.left)+'" stroke="#79cbd4" stroke-width="4"/>'+
   marker(x(r.t),y(r.t),"#a4d5ed")+marker(x(r.t),y(r.right),"#f1e9dc")+
   '<circle cx="'+x(r.t)+'" cy="'+y(r.left)+'" r="4.5" stroke="#f1e9dc" stroke-width="1.8" fill="#0a1524"/>'
 });
 $("#graph-ks").innerHTML=diagram;
 const summary="i = "+i+" · F₀(xᵢ) = "+num(r.t)+" · Fₙ(xᵢ⁻) = "+num(r.left)+" · Fₙ(xᵢ) = "+num(r.right)+" · (i/n−F₀) = "+num(r.plus)+" · (F₀−(i−1)/n) = "+num(r.minus);
 $("#ks-observation").textContent=summary;
 $("#graph-ks").setAttribute("aria-label",summary);
 $("#ks-plus").textContent=num(dp);$("#ks-minus").textContent=num(dm);$("#ks-d").textContent=num(d);
 $("#ks-p").textContent=example.p.toFixed(6);
 const reject=example.p<=alpha;
 $("#ks-decision").classList.toggle("reject",reject);
 $("#ks-decision-zh").textContent=reject?"p ≤ α，拒绝 H₀。":"p > α，不能拒绝 H₀。";
 $("#ks-decision-en").textContent=reject?"p ≤ α: reject H₀.":"p > α: fail to reject H₀.";
}
ksSample.addEventListener("change",()=>{ksPoint.value=String(ksExamples[ksSample.value].point);updateKS();});
ksPoint.addEventListener("input",updateKS);ksAlpha.addEventListener("change",updateKS);document.addEventListener("course-language-change",updateKS);updateKS();
}
// Keep explicit legacy anchor targets visible after relocation.
document.querySelectorAll("[data-learn-home]").forEach(a=>a.setAttribute("href",location.hostname==="learn.light-year.space"?"/":"/learn/"));
})();

/* Load the local-only reading marker on published Learn pages; no course logic changes. */
if(location.protocol==='https:'&&location.hostname==='learn.light-year.space'){
  const marker=document.createElement('script');marker.src='/home/learn-reading.js?v=library-2';document.head.append(marker);
}

/* Non-life presentation shell only. Reuse the existing live language control
   and exact course navigation nodes; original syllabus and computations stay intact. */
(() => {
  const body=document.body, old=document.querySelector('.site-header'), course=old?.querySelector('.course-nav'), language=document.getElementById('language');
  if(!old||!course||!language||!document.querySelector('#main h1')||body.dataset.learnSky)return;
  body.dataset.learnSky='non-life';
  const sky=document.createElement('div');sky.className='library-sky';sky.setAttribute('aria-hidden','true');
  sky.innerHTML='<div class="library-nebula"></div><div class="library-cloudlight"></div><div class="library-starlight"></div><div class="library-nearstars"></div>';
  body.prepend(sky);
  const mast=document.createElement('header');mast.className='library-mast';
  mast.innerHTML='<div class="library-navwrap"><a class="brand library-brand" href="https://www.light-year.space/"><img src="/home/star.svg" width="42" height="42" alt=""><span>Light-year</span></a><nav id="library-nav" aria-label="Learning navigation"><a data-library-link="bookmarks"><span lang="zh-CN">书签</span><span lang="en">Bookmarks</span></a><a data-library-link="roadmap"><span lang="zh-CN">路线</span><span lang="en">Roadmap</span></a><a data-library-link="courses"><span lang="zh-CN">藏书</span><span lang="en">Library</span></a></nav><div class="library-tools"><button id="library-menu" type="button" aria-controls="library-nav" aria-expanded="false" aria-label="导航菜单"><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M2.5 6h19m-19 6h19m-19 6h19"/></svg></button></div></div>';
  mast.querySelector('.library-tools').prepend(language);
  const sub=document.createElement('div');sub.className='shell course-subnav';sub.append(course);
  old.replaceWith(mast,sub);
  const publicLearn=location.hostname==='learn.light-year.space', root=publicLearn?'/':'/learn/';
  const norm=p=>p.replace(/^\/learn\//,'/').replace(/index\.html$/,'');
  for(const a of course.querySelectorAll('a[href]'))if(norm(new URL(a.href).pathname)===norm(location.pathname))a.setAttribute('aria-current','page');
  function sync(){
    const zh=document.documentElement.lang.startsWith('zh'), edition=root+(zh?'zh/':'');
    language.textContent=zh?'EN':'中';
    language.setAttribute('aria-label',zh?'Switch to English':'切换为中文');
    mast.querySelector('[data-library-link="bookmarks"]').href=edition+'#bookmarks';
    mast.querySelector('[data-library-link="roadmap"]').href=root+'career-roadmap/';
    mast.querySelector('[data-library-link="courses"]').href=edition+'#courses';
    mast.querySelector('#library-nav').setAttribute('aria-label',zh?'学习导航':'Learning navigation');
  }
  document.addEventListener('course-language-change',sync);addEventListener('pageshow',sync);sync();
  const footer=document.querySelector('footer.shell');
  if(footer){footer.classList.add('library-footer');footer.innerHTML='<span>© <span id="year">'+new Date().getFullYear()+'</span> Isaac Cheney</span>'}
  const actions=document.createElement('div');actions.className='folio-sky-actions';
  actions.innerHTML='<button class="library-sky-toggle" id="library-sky-toggle" type="button" aria-pressed="false" hidden><svg aria-hidden="true" viewBox="0 0 16 16"><path class="sky-pause" d="M4 2h3v12H4zM9 2h3v12H9z"/><path class="sky-play" d="M4 2l10 6L4 14z"/></svg><span>暂停星光</span></button>';
  const intro=document.querySelector('#main .page-intro')||document.querySelector('#main h1').parentElement;
  intro.append(actions);
  const style=document.createElement('link');style.rel='stylesheet';style.href='/home/learn-sky.css';document.head.append(style);
  const motion=document.createElement('script');motion.src='/home/learn-sky.js?v=non-life-1';document.head.append(motion);
})();
