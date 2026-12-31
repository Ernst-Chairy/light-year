(() => {
  'use strict';
  const selector=document.getElementById('status');
  if(!selector)return;
  const rows=JSON.parse(document.getElementById('case-data').textContent);
  const fmt=n=>n.toLocaleString('en-US');
  const set=(id,value)=>document.getElementById(id).textContent=value;
  function el(tag,text,cls){const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e}
  function render(){
    const data=rows.filter(r=>selector.value==='all'||r.status===selector.value);
    const budget=data.reduce((s,r)=>s+r.baseline_cny,0),actual=data.reduce((s,r)=>s+r.actual,0),forecast=data.reduce((s,r)=>s+r.forecast,0);
    set('budget',fmt(budget));set('actual',fmt(actual));set('forecast',fmt(forecast));
    set('done',data.filter(r=>r.status==='done').length);
    set('delayed',data.filter(r=>r.status!=='done'&&r.forecast_finish>r.baseline_finish).length);
    set('ratio',budget?(100*actual/budget).toFixed(1)+'%':'—');
    const bars=document.getElementById('bars'),table=document.getElementById('evidence');
    bars.replaceChildren();table.replaceChildren();
    for(const r of data){
      const block=el('div',undefined,'bi-task');block.append(el('strong',r.task_id));
      for(const [value,cls] of [[r.baseline_cny,'budget'],[r.forecast,'forecast']]){
        const track=el('div',undefined,'bi-track '+cls);track.setAttribute('aria-hidden','true');
        const fill=el('i');fill.style.width=(100*value/30000)+'%';track.append(fill);
        block.append(track,el('span',fmt(value),'bi-value'));
      }
      bars.append(block);
      const tr=el('tr');
      if(r.status!=='done'&&r.forecast_finish>r.baseline_finish)tr.classList.add('delayed-row');
      for(const v of [r.task_id,fmt(r.baseline_cny),fmt(r.actual),fmt(r.forecast),r.baseline_finish,r.forecast_finish])tr.append(el('td',v));
      table.append(tr);
    }
  }
  selector.addEventListener('change',render);render();
})();

/* Power BI's opt-in study folio. The shared commercial course controller,
   authored lesson content and translated course links remain intact. */
(() => {
  const body=document.body, old=document.querySelector('header.ly-mast'), course=old?.querySelector('nav'), language=document.getElementById('language'),intro=document.querySelector('#main .excel-title');
  if(body.dataset.section!=='powerbi'||!old||!course||!language||!intro||body.dataset.learnSky)return;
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
