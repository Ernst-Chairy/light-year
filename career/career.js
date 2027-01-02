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
'use strict';
const key='light-year.language';
const tracks={
 project:{title:['项目管理','Project management'],checks:[
 ['一份明确范围、交付物和验收条件的项目简报','A project brief with scope, deliverables and acceptance criteria'],
 ['一张注明依赖关系、负责人和里程碑的进度表','A schedule showing dependencies, owners and milestones'],
 ['一份说明概率、影响和应对措施的风险登记表','A risk register with likelihood, impact and responses'],
 ['一页说明当前状态、阻碍和所需决策的汇报','A one-page status update covering blockers and decisions needed']
 ],next:[
 ['先给虚构项目写出一页简报：什么属于范围，什么不属于？','Write a one-page charter for an imaginary project. What is inside and outside its scope?'],
 ['把交付物拆为六至十项任务，标记前后关系。','Break the deliverable into six to ten tasks and mark their dependencies.'],
 ['选三件可能出错的事，为每项写出应对动作。','Choose three plausible risks and write a response to each.'],
 ['用不超过一页的汇报，请读者做出一个具体决定。','Write a one-page update that asks the reader for one specific decision.']
 ]},
 management:{title:['经营与商业分析','Management and business analysis'],checks:[
 ['一张能标出等待、返工与交接点的流程图','A process map identifying waits, rework and handovers'],
 ['一套包含分母、口径和时间范围的基线指标','Baseline metrics with denominators, definitions and time windows'],
 ['一份区分证据与假设的根因分析','A root-cause analysis distinguishing evidence from hypotheses'],
 ['一个含成功标准、成本和风险的试点方案','A pilot plan with success criteria, costs and risks']
 ],next:[
 ['画出一个模拟订单从生成到送达的过程。哪一步需要等待？','Map a simulated order from placement to delivery. Where does waiting occur?'],
 ['为耗时、失败率和成本定义三个可计算的指标。','Define three measurable indicators for time, failure rate and cost.'],
 ['列出两个可能解释瓶颈的假设，再写出如何验证。','List two plausible explanations for a bottleneck and how you would test them.'],
 ['设计一个小试点，用明确的对照与停止条件判断效果。','Design a small pilot with a clear comparison and stopping condition.']
 ]},
 bi:{title:['商业智能与数据分析','Business intelligence'],checks:[
 ['一份含字段类型、主键和缺失值约定的数据字典','A data dictionary covering types, primary keys and missing values'],
 ['一组可复现的查询，能正确处理连接与聚合','Reproducible queries that handle joins and aggregation correctly'],
 ['一张核对过总量、分母和边界情况的指标看板','A dashboard with reconciled totals, denominators and edge cases'],
 ['一页说明发现、局限和行动建议的分析备忘录','A decision memo describing findings, limitations and a proposed action']
 ],next:[
 ['生成十行虚构订单和客户数据，写明每个字段的含义。','Create ten synthetic order and customer rows, then document each field.'],
 ['写一个按地区统计订单的查询，检查连接是否放大行数。','Write a query counting orders by region and check whether joins multiply rows.'],
 ['手工核对三项指标的总数，并让图表展示统一口径。','Reconcile three metrics by hand, then chart them using consistent definitions.'],
 ['从一张图中提炼一项发现，说明它不能证明什么。','Extract one finding from a chart and state what it cannot prove.']
 ]},
 finance:{title:['金融与经营财务分析','Financial analysis'],checks:[
 ['一份内部一致的虚构收入、成本与利润表','An internally consistent fictional revenue, cost and profit statement'],
 ['一个明确输入假设与公式的情景模型','A scenario model with explicit input assumptions and formulas'],
 ['一张检验关键假设变化的敏感性表','A sensitivity table testing changes to key assumptions'],
 ['一份区分风险、数据和判断的短报告','A short report separating risk, data and judgement']
 ],next:[
 ['为虚构企业填写收入、变动成本、固定成本与利润。','Build a fictional income statement with revenue, variable costs, fixed costs and profit.'],
 ['写出销量和单价的两种情景，核对利润公式。','Create two volume and price scenarios and verify your profit formula.'],
 ['改变销量或成本，比较对现金流与利润的作用。','Vary volume or costs and compare the effect on cash flow and profit.'],
 ['总结哪个假设最影响结论，以及哪些数据仍缺失。','Summarise which assumption most affects the result and what evidence is missing.']
 ]},
 'market-development':{title:['海外市场开拓','International market development'],checks:[
 ['一份有来源日期及局限的市场筛选表','A market screening table with source dates and limitations'],
 ['一份区分已证实需求与待核线索的客户/渠道清单','A customer and channel list distinguishing verified demand from leads'],
 ['一页包含范围、验收与待授权商务条款的方案','A one-page proposal with scope, acceptance and commercial terms to verify'],
 ['一套有责任人、下一证据和停止条件的受控试点关口','Bounded pilot gates with owners, next evidence and stop conditions']
 ],next:[
 ['从真实市场筛选案例出发，选择值得继续验证的一个场景。','Start with the real market-screen case and choose one use case worth investigating.'],
 ['为一个未证实的需求写出如何核实及由谁核实。','State how and by whom an unverified need could be checked.'],
 ['写清交付物与验收，报价和付款条件保留待核。','Specify deliverables and acceptance; mark pricing and payment terms for verification.'],
 ['提出一个继续／暂缓／停止的明确判断及复核条件。','Propose a go, defer or stop decision and its review criteria.']
 ]}
};
const track=document.getElementById('track'),checks=document.getElementById('checks'),count=document.getElementById('count'),progress=document.getElementById('progress'),next=document.getElementById('next'),language=document.getElementById('language');
const state=Object.fromEntries(Object.keys(tracks).map(id=>[id,[false,false,false,false]]));
const labels=Array.from(document.querySelectorAll('[data-en]'),el=>[el,el.dataset.zh??el.textContent,el.dataset.en]);
let english=false;
const tr=pair=>pair[english?1:0];
function update(){
 const values=state[track.value],n=values.filter(Boolean).length,first=values.indexOf(false);
 count.textContent=n+' / '+values.length;progress.value=n;progress.max=values.length;
 progress.setAttribute('aria-label',english?'Checklist completion':'清单完成数');
 next.textContent=first===-1?tr(['四项成果都已勾选。任选一项，向别人解释你的方法、证据与局限，再回头复核。','All four deliverables checked. Choose one, explain your method, evidence and limitations to another person, then review it.']):tr(tracks[track.value].next[first]);
}
function render(){
 if(!track)return;
 const id=track.value,data=tracks[id];document.getElementById('track-title').textContent=tr(data.title);
 checks.replaceChildren(...data.checks.map((pair,i)=>{
   const label=document.createElement('label'),box=document.createElement('input'),span=document.createElement('span');
   label.className='check';box.type='checkbox';box.checked=state[id][i];span.textContent=tr(pair);
   box.addEventListener('change',()=>{state[id][i]=box.checked;update();});label.append(box,span);return label;
 }));update();
}
function useLanguage(val){
 english=val;document.documentElement.lang=val?'en':'zh-CN';
 for(const [el,zh,en] of labels)el.textContent=val?en:zh;
 for(const el of document.querySelectorAll('[data-label-en]'))el.setAttribute('aria-label',val?el.dataset.labelEn:el.dataset.labelZh);
 document.title=document.querySelector('h1').textContent+' · Light-Year'; scenario();
 language.textContent=val?'中':'EN';language.setAttribute('aria-label',val?'切换为中文':'Switch to English');render();
}
function scenario(){
 const el=id=>document.getElementById(id),fmt=n=>new Intl.NumberFormat(english?'en-US':'zh-CN').format(n);
 if(el('recovery')){
  const choice=el('recovery').value, vendor=choice==='vendor', train=choice==='training';
  const finish=2+Math.max(7-(vendor?2:0),3-(train?2:0))+2+1;
  const spend=48000+(vendor?6000:train?2000:0),loss=Math.max(0,finish-10)*4000;
  el('rollout-result').textContent=english?
   'Finish: day '+finish+'. Spend: CNY '+fmt(spend)+'. Budget left: '+fmt(55000-spend)+'. Delay loss: '+fmt(loss)+'. Comparison cost: '+fmt(spend+loss)+'.':
   '第 '+finish+' 天完工；执行费用 '+fmt(spend)+' 元，预算余 '+fmt(55000-spend)+' 元；迟交损失 '+fmt(loss)+' 元，比较总成本 '+fmt(spend+loss)+' 元。';
 }
 if(el('price')){
  const price=Number(el('price').value), revenue=120*price+60*160, cm=revenue-120*65-60*100-1200-900;
  const rate=(100*cm/revenue).toFixed(2),delta=cm-5100;
  el('margin-result').textContent=english?
   'M2 revenue: CNY '+fmt(revenue)+'. Contribution: '+fmt(cm)+' ('+rate+'%). Change from observed M2: '+fmt(delta)+'.':
   'M2 收入 '+fmt(revenue)+' 元；贡献 '+fmt(cm)+' 元（'+rate+'%）；较 M2 实际贡献变化 '+fmt(delta)+' 元。';
 }
}
for(const form of document.querySelectorAll('.lab-form')){
 form.addEventListener('change',scenario);
 form.addEventListener('reset',()=>setTimeout(scenario,0));
}
function read(){return (document.body.dataset.gateway?document.documentElement.lang:LightYearLanguage.read())==='en';}
language.addEventListener('click',()=>{useLanguage(!english);LightYearLanguage.remember(document.documentElement.lang);});
track?.addEventListener('change',render);
document.getElementById('clear')?.addEventListener('click',()=>{Object.values(state).forEach(a=>a.fill(false));render();});
window.addEventListener('pageshow',()=>useLanguage(read()));
window.addEventListener('storage',e=>{if(e.key===key)useLanguage(read());});
useLanguage(read());
})();
