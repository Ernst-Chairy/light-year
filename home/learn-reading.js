/* Learn: one local reading mark. Never send data, query, fragment, form values or history. */
(() => {
  const gateway=document.body.dataset.gateway==='learn' && document.body.dataset.section==='catalogue';
  const publicLearn=location.protocol==='https:'&&location.hostname==='learn.light-year.space';
  const routes=new Set(["/career-roadmap/","/career-roadmap/week-1/","/career-roadmap/week-2/","/career-roadmap/week-3/","/career-roadmap/week-4/","/english/","/english/lessons/data-brief/","/english/lessons/","/english/lessons/introduction/","/english/lessons/opinion/","/english/lessons/project-update/","/english/practice/","/english/roadmap/","/excel/analysis/","/excel/cleaning/","/excel/","/excel/resources/","/japanese/","/japanese/kana/","/japanese/lessons/clarification/","/japanese/lessons/daily-schedule/","/japanese/lessons/greetings/","/japanese/lessons/","/japanese/lessons/introductions/","/japanese/lessons/particles/","/japanese/lessons/verbs/","/japanese/practice/grammar/","/japanese/practice/","/japanese/roadmap/","/market-entry/financial-model/","/market-entry/","/market-entry/macro/","/market-entry/trade/","/market-entry/working-capital/","/non-life/chapters/","/non-life/credibility/buhlmann/formulas/","/non-life/credibility/buhlmann/","/non-life/credibility/buhlmann/practice/","/non-life/credibility/","/non-life/credibility/limited/formulas/","/non-life/credibility/limited/","/non-life/credibility/limited/lab/","/non-life/credibility/limited/practice/","/non-life/","/non-life/inference/bayes/formulas/","/non-life/inference/bayes/","/non-life/inference/bayes/lab/","/non-life/inference/bayes/practice/","/non-life/inference/bayes/prediction/","/non-life/inference/fit/formulas/","/non-life/inference/fit/","/non-life/inference/fit/lab/","/non-life/inference/fit/practice/","/non-life/inference/","/non-life/inference/mle/formulas/","/non-life/inference/mle/","/non-life/inference/mle/practice/","/non-life/models/aggregate/formulas/","/non-life/models/aggregate/","/non-life/models/aggregate/practice/","/non-life/models/contract/formulas/","/non-life/models/contract/","/non-life/models/contract/lab/","/non-life/models/contract/practice/","/non-life/models/frequency/formulas/","/non-life/models/frequency/","/non-life/models/frequency/lab/","/non-life/models/frequency/practice/","/non-life/models/","/non-life/models/severity/formulas/","/non-life/models/severity/","/non-life/models/severity/lab/","/non-life/models/severity/normal/","/non-life/models/severity/practice/","/non-life/models/simulation/formulas/","/non-life/models/simulation/","/non-life/models/simulation/practice/","/non-life/practice/","/non-life/ratemaking/","/non-life/ratemaking/rating/formulas/","/non-life/ratemaking/rating/","/non-life/ratemaking/rating/practice/","/non-life/ratemaking/rating/rate-level/","/non-life/ratemaking/utility/formulas/","/non-life/ratemaking/utility/","/non-life/ratemaking/utility/practice/","/non-life/revision/","/non-life/tools/","/power-bi/dashboard/","/power-bi/","/power-bi/measures/","/power-bi/model/","/project-management/control/","/project-management/","/project-management/planning/","/python/basics/","/python/","/python/quality/","/python/report/","/sql/analysis/","/sql/basics/","/sql/","/sql/joins/"]);
  const key='light-year.learn.last-route.v1';
  const route=location.pathname.replace(/^\/learn\//,'/').replace(/\/index\.html$/,'/').replace(/([^/])$/,'$1/');
  const courseNames={
    'non-life':['Non-life actuarial science','非寿险精算学'],'japanese':['Japanese foundations','日语入门'],
    'english':['English in practice','自然英语'],'excel':['Excel','商业分析 Excel'],'sql':['SQL','SQL 经营分析'],
    'python':['Python','Python 经营分析'],'power-bi':['Power BI','Power BI'],'project-management':['Project management','项目管理'],
    'career-roadmap':['Four-week pathway','四周学习路线'],'market-entry':['Market entry','市场进入']
  };
  const chapterNames={
    'models':'模型','frequency':'损失次数','severity':'损失程度','contract':'合同模型','aggregate':'总损失','simulation':'模拟',
    'normal':'正态模型','inference':'统计推断','mle':'最大似然','fit':'拟合检验','bayes':'贝叶斯','ratemaking':'费率厘定',
    'utility':'效用','rating':'费率计算','rate-level':'费率水平','credibility':'信度','limited':'有限波动','buhlmann':'Bühlmann',
    'formulas':'公式','lab':'实验','practice':'练习','tools':'工具','revision':'复习','chapters':'章节','prediction':'预测',
    'lessons':'课程','greetings':'问候','introductions':'自我介绍','clarification':'澄清','particles':'助词','verbs':'动词',
    'daily-schedule':'日程','kana':'假名','grammar':'语法','roadmap':'学习路线','introduction':'自我介绍','opinion':'表达观点',
    'project-update':'项目汇报','data-brief':'数据简报','cleaning':'数据清洗','analysis':'经营分析','resources':'学习资源',
    'basics':'基础','joins':'关联查询','quality':'数据质量','report':'分析报告','model':'数据模型','measures':'度量值',
    'dashboard':'看板','planning':'项目计划','control':'项目控制','macro':'宏观数据','trade':'贸易证据',
    'financial-model':'财务模型','working-capital':'营运资金','week-1':'第一周','week-2':'第二周','week-3':'第三周','week-4':'第四周'
  };
  function read(){
    if(!publicLearn)return null;
    try{const v=localStorage.getItem(key);return routes.has(v)?v:null}catch{return null}
  }
  function remember(){
    if(!publicLearn||!routes.has(route))return;
    const prior=read(),parts=route.split('/').filter(Boolean);
    if(parts.length===1&&prior&&prior!==route&&prior.startsWith(route))return;
    try{localStorage.setItem(key,route)}catch{}
  }
  if(!gateway){remember();addEventListener('pageshow',remember);return}
  document.body.classList.add('library-enhanced');
  document.getElementById('year').textContent=String(new Date().getFullYear());
  const menu=document.getElementById('library-menu'),mast=document.querySelector('.library-mast'),nav=document.getElementById('library-nav');
  function menuState(open){mast.classList.toggle('menu-open',open);menu.setAttribute('aria-expanded',String(open));}
  function menuLabel(){menu.setAttribute('aria-label',document.documentElement.lang==='en'?'Navigation menu':'导航菜单')}
  menu.addEventListener('click',()=>menuState(menu.getAttribute('aria-expanded')!=='true'));
  nav.addEventListener('click',e=>{if(e.target.closest('a'))menuState(false)});
  document.addEventListener('keydown',e=>{if(e.key==='Escape'&&menu.getAttribute('aria-expanded')==='true'){menuState(false);menu.focus()}});
  const width=matchMedia('(max-width:900px)');width.addEventListener('change',()=>menuState(false));
  function openRhythm(){if(location.hash==='#routine')document.getElementById('routine').open=true}
  addEventListener('hashchange',openRhythm);openRhythm();
  const box=document.getElementById('reading-return'),link=document.getElementById('reading-link'),name=document.getElementById('reading-name');
  function show(){
    menuLabel();
    const path=read();box.hidden=!path;
    if(!path){link.removeAttribute('href');name.textContent='';return}
    const parts=path.split('/').filter(Boolean),en=document.documentElement.lang==='en';
    const title=courseNames[parts[0]][en?0:1];
    const chapter=parts.slice(1).map(s=>en?s.replace(/-/g,' ').replace(/\b[a-z]/g,c=>c.toUpperCase()):(chapterNames[s]||s)).join(' / ');
    name.textContent=title+(chapter?' · '+chapter:'');
    link.href=path;
  }
  document.getElementById('reading-clear').addEventListener('click',()=>{try{if(publicLearn)localStorage.removeItem(key)}catch{}show()});
  document.getElementById('language').addEventListener('click',()=>queueMicrotask(show));
  addEventListener('pageshow',show);addEventListener('storage',e=>{if(e.key===key)show()});show();
})();
