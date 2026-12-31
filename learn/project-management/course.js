/* Generated from the same schedule and expense inputs as the lesson. */
(() => {
  'use strict';
  const data = {"baseline":{"rows":{"A":[0,2,0],"B":[2,6,0],"C":[2,5,1],"D":[6,8,0],"E":[8,9,0]},"finish":9,"direct":48000,"headroom":7000,"late":0,"loss":0,"total":48000},"hold":{"rows":{"A":[0,2,0],"B":[2,9,0],"C":[2,5,4],"D":[9,11,0],"E":[11,12,0]},"finish":12,"direct":48000,"headroom":7000,"late":2,"loss":8000,"total":56000},"vendor":{"rows":{"A":[0,2,0],"B":[2,7,0],"C":[2,5,2],"D":[7,9,0],"E":[9,10,0]},"finish":10,"direct":54000,"headroom":1000,"late":0,"loss":0,"total":54000},"training":{"rows":{"A":[0,2,0],"B":[2,9,0],"C":[2,3,6],"D":[9,11,0],"E":[11,12,0]},"finish":12,"direct":50000,"headroom":5000,"late":2,"loss":8000,"total":58000}};
  const select = document.getElementById('pm-scenario');
  if (!select) return;
  const fmt = new Intl.NumberFormat('en-US');
  function render(){
    const s=data[select.value]; if(!s)return;
    for(const key of ['finish','late','direct','headroom','loss','total']) document.getElementById('metric-'+key).textContent=fmt.format(s[key]);
    for(const el of document.querySelectorAll('[data-interval]')){ const [start,end]=s.rows[el.dataset.interval]; el.textContent=start+'–'+end; }
    for(const el of document.querySelectorAll('.gantt-cell[data-task]')){
      const [start,end,float]=s.rows[el.dataset.task], day=Number(el.dataset.day);
      el.classList.toggle('critical',start<day&&day<=end&&float===0);
      el.classList.toggle('scheduled',start<day&&day<=end&&float!==0);
    }
  }
  select.addEventListener('change',render);
  render();
})();

/* Project management's opt-in study folio. The shared commercial course controller,
   authored lesson content and translated course links remain intact. */
(() => {
  const body=document.body, old=document.querySelector('header.ly-mast'), course=old?.querySelector('nav'), language=document.getElementById('language'),intro=document.querySelector('#main .excel-title');
  if(body.dataset.section!=='project-management'||!old||!course||!language||!intro||body.dataset.learnSky)return;
  body.dataset.learnSky='course';
  const sky=document.createElement('div');sky.className='library-sky';sky.setAttribute('aria-hidden','true');
  sky.innerHTML='<div class="library-nebula"></div><div class="library-cloudlight"></div><div class="library-starlight"></div><div class="library-nearstars"></div>';
  body.prepend(sky);
  const mast=document.createElement('header');mast.className='library-mast';
  mast.innerHTML='<div class="library-navwrap"><a class="brand library-brand" href="https://www.light-year.space/"><img src="/home/star.svg" width="42" height="42" alt=""><span>Light-year</span></a><nav id="library-nav" aria-label="Learning navigation"><a data-library-link="bookmarks"></a><a data-library-link="roadmap"></a><a data-library-link="courses"></a></nav><div class="library-tools"><button id="library-menu" type="button" aria-controls="library-nav" aria-expanded="false" aria-label="导航菜单"><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M2.5 6h19m-19 6h19m-19 6h19"/></svg></button></div></div>';
  mast.querySelector('.library-tools').prepend(language);
  const sub=document.createElement('div');sub.className='shell course-subnav';course.classList.add('course-nav');sub.append(course);
  old.replaceWith(mast,sub);
  const publicLearn=location.hostname==='learn.light-year.space',root=publicLearn?'/':'/learn/';
  const norm=p=>p.replace(/^\/learn\//,'/').replace(/index\.html$/,'');
  for(const a of course.querySelectorAll('a[href]'))if(norm(new URL(a.href).pathname)===norm(location.pathname))a.setAttribute('aria-current','page');
  function sync(){
    const zh=document.documentElement.lang.startsWith('zh'),edition=root+(zh?'zh/':'');
    const links=[['bookmarks',zh?'书签':'Bookmarks',edition+'#bookmarks'],['roadmap',zh?'路线':'Roadmap',root+'career-roadmap/'],['courses',zh?'藏书':'Library',edition+'#courses']];
    for(const [id,label,href] of links){const a=mast.querySelector('[data-library-link="'+id+'"]');a.textContent=label;a.href=href}
    mast.querySelector('#library-nav').setAttribute('aria-label',zh?'学习导航':'Learning navigation');
    course.setAttribute('aria-label',zh?'课程导航':'Course navigation');
  }
  new MutationObserver(sync).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
  addEventListener('pageshow',sync);sync();
  const footer=document.querySelector('footer.shell');
  if(footer){footer.className='shell library-footer';footer.innerHTML='<span>© <span id="year">'+new Date().getFullYear()+'</span> Isaac Cheney</span>'}
  const actions=document.createElement('div');actions.className='folio-sky-actions';
  actions.innerHTML='<button class="library-sky-toggle" id="library-sky-toggle" type="button" aria-pressed="false" hidden><svg aria-hidden="true" viewBox="0 0 16 16"><path class="sky-pause" d="M4 2h3v12H4zM9 2h3v12H9z"/><path class="sky-play" d="M4 2l10 6L4 14z"/></svg><span>暂停星光</span></button>';
  intro.append(actions);
  const motion=document.createElement('script');motion.src='/home/learn-sky.js?v=course-1';document.head.append(motion);
})();
