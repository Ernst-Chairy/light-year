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
 const $=id=>document.getElementById(id), storage='light-year.english.v1';
 const quiz=Boolean($('quiz-progress'));
 if(document.body.dataset.enPage==='home'){
  const bookmarks={'#lessons':['lessons/',''],'#practice':['practice/','#practice'],'#quiz-progress':['practice/','#quiz-progress'],'#answers':['practice/','#answers'],'#question':['practice/','#question'],'#path':['roadmap/','#path']};
  const target=bookmarks[location.hash];
  if(target){const prefix=location.hostname==='learn.light-year.space'?'/english/':'/learn/english/';location.replace(prefix+target[0]+target[1]);return}
 }
 const read=(k,d)=>{try{return JSON.parse(localStorage.getItem(k))??d}catch{return d}};
 const save=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch{}};
 let english=LightYearLanguage.read()==='en';
 const tr=(zh,en)=>english?en:zh;
 const labels=[...document.querySelectorAll('[data-en]')].map(el=>[el,el.textContent,el.dataset.en]);
 // Each question is a new example. The choices are in English even in Chinese mode.
 const q=[
 ['选择最自然的表达：“我从小就喜欢科幻小说，至今仍喜欢。”','Which sentence naturally expresses an interest that began in childhood and continues today?',['I enjoyed science fiction when I was a child, but not now.','I’ve loved science fiction since I was a child.','I’m loving science fiction yesterday.','I’ve liked science fiction since three years.'],1,'since 引导过去的时间起点，have loved 表示从过去持续到现在；A句明确说现在不喜欢。','Since introduces a starting point in the past. The present perfect connects past and present; the first option explicitly says the interest ended.'],
 ['你通常每周踢球，但这个月正在学游泳。选出对应的句子。','You usually play football each week but are learning to swim this month. Which sentence matches?',['I play football every week, but I’m learning to swim this month.','I’m playing football every week, but I learned to swim last year.','I used to play football and I never swim.','I played football last week because I know how to swim.'],0,'play 表示经常性的习惯；am learning 指这个月正在进行的活动。','Use the present simple for a regular habit and the present continuous for a temporary activity.'],
 ['朋友说她喜欢历史游戏。你想请她具体说明原因，应该怎么问？','A friend says she likes historical games. Which question invites her to explain why?',['Do you play games?','Did you buy that game?','What is it about historical games that appeals to you?','You don’t like games, do you?'],2,'What is it about X that appeals to you? 询问具体的吸引力，比是非问题更容易引出详细回答。','The question asks what specifically attracts her. The other questions ask for confirmation or unrelated details.'],
 ['你想表达“我想提高英语口语能力”，哪个搭配最自然？','Which phrase expresses the goal of becoming better at spoken English?',['Increase my spoken English.','Raise my speaking English.','Enlarge my English language.','Improve my spoken English.'],3,'improve 强调质量或能力提高；increase 常搭配数量、频率或水平等可量化指标。','Improve naturally describes becoming better at a skill; increase typically describes a rise in amount, quantity or frequency.'],
 ['新路线开通后通勤时间缩短，但没有做因果分析。选出最严谨的陈述。','Commutes became shorter after a new route opened, but there was no causal analysis. Which claim is appropriately cautious?',['The new route may have contributed to the reduction.','The new route definitely caused every minute of the reduction.','No other factors could have changed.','The new route proves that all transport policies work.'],0,'may have contributed 表达一种可能解释，并不把先后发生的事情当作已证实的因果。','May have contributed suggests a possible explanation without treating timing as proof of causation.'],
 ['同事主张立即扩大项目，你理解她的理由但希望先核实成本。选择礼貌而明确的回应。','A colleague wants to expand a project now. You understand her reasons but want to check costs first. Which response is constructive?',['That’s wrong. There is no debate.','I see why you want to expand, but could we check the costs first?','I agree completely; there is nothing to check.','Forget it. I don’t want to discuss it.'],1,'先识别对方理由，再用具体请求作出不同意见，而不否定对方个人。','This acknowledges the reasoning before proposing a concrete check, without dismissing the person.'],
 ['请选择描述证据局限性的句子：我们只有一周的数据。','Which sentence accurately qualifies evidence collected over just one week?',['One week is always enough to establish a trend.','The results are completely conclusive.','The sample is limited, so I wouldn’t draw a long-term conclusion yet.','The trend can never be investigated.'],2,'limited sample 表示样本有限；wouldn’t ... yet 表示暂不下结论，不意味着以后无法研究。','The limited data justify postponing a long-term conclusion, not abandoning investigation.'],
 ['你愿意支持提案，但条件是先通过安全检查。选择准确的条件表达。','You support a proposal only if it passes its safety checks first. Which sentence expresses that condition?',['I’d support it despite failing every check.','I’d support it before any checks take place.','I’d support it regardless of the results.','I’d support it provided that it passes the safety checks.'],3,'provided that 表示前提条件；regardless of 则表示不受结果约束。','Provided that introduces a required condition; regardless of explicitly removes the condition.'],
 ['你已完成幻灯片，但尚未检查数字。选择清楚的进度汇报。','Your slides are ready, but the figures have not been checked. Which update distinguishes the two states?',['The entire project is fully verified.','I’ve finished the slides, but I haven’t checked the figures yet.','I’m going to finish the slides after the figures have been checked.','The figures must all be correct because the slides are ready.'],1,'have finished 与 haven’t checked ... yet 形成已完成和待完成的清楚对比。','The present perfect distinguishes a completed step from one that remains unfinished.'],
 ['你需要推迟周二会议到周四。哪句话给出明确而礼貌的替代方案？','You need to move a Tuesday meeting to Thursday. Which request is polite and specific?',['Cancel every future meeting.','We need to wait for a time.','Make the Tuesday meeting disappear.','Could we reschedule Tuesday’s meeting for Thursday?'],3,'reschedule ... for Thursday 清楚说明新的安排，而不是含糊地说“等一段时间”。','Reschedule ... for Thursday proposes a specific new time; the other choices are vague or change the intended outcome.'],
 ['经理询问为什么报告还不能定稿。初稿已经完成，你在等待最终核准。哪句与事实一致？','A manager asks why a report isn’t final. The draft is ready and you are waiting for approval. Which reply matches those facts?',['The draft is ready, but we’re still waiting for approval.','Approval was granted yesterday.','We haven’t begun drafting the report.','There is no need for anyone to approve it.'],0,'still waiting for 说明某项依赖仍未解决；draft is ready 表明已完成初稿。','Still waiting for describes an unresolved dependency, while draft is ready states the work that is complete.'],
 ['项目有一个未知问题，你准备先核实，而不是承诺今天完成。选择最诚实的下一步。','An issue remains unresolved. You plan to check it before promising completion today. Which update is accurate?',['I guarantee everything will be done today.','There cannot be an issue.','I’ll investigate the issue and confirm the timeline once I know more.','The issue has already been resolved.'],2,'once I know more 表示在获得更多信息后确认时间，避免在信息不足时给出不可靠的承诺。','This gives a concrete next action and conditions the timeline on evidence instead of making an unsupported promise.']
 ];
 const old=read(storage,{});let selected=Array(q.length).fill(null);
 if(Array.isArray(old?.answers)&&old.answers.length===q.length)selected=old.answers.map(v=>Number.isInteger(v)&&v>=0&&v<4?v:null);
 let index=Number.isInteger(old?.index)&&old.index>=0&&old.index<q.length?old.index:0;
 function persist(){save(storage,{answers:selected,index})}
 function render(){
  const [zh,en,opts,right,whyZh,whyEn]=q[index],answered=selected[index]!==null,done=selected.filter(v=>v!==null).length,score=selected.filter((v,i)=>v===q[i][3]).length;
  $('quiz-count').textContent=tr(`第 ${index+1} / ${q.length} 题 · 已答 ${done}`,`Question ${index+1} / ${q.length} · ${done} answered`);$('quiz-score').textContent=tr(`答对 ${score} 题`,`Correct: ${score}`);$('quiz-progress').value=done;
  $('question').textContent=tr(zh,en);$('answers').replaceChildren();
  opts.forEach((option,i)=>{const b=document.createElement('button');b.type='button';b.lang='en';b.textContent=option;b.disabled=answered;if(answered&&i===right){b.classList.add('correct');b.setAttribute('aria-label',option+tr('（正确答案）',' (correct answer)'))}
   if(answered&&i===selected[index]&&i!==right){b.classList.add('incorrect');b.setAttribute('aria-label',option+tr('（你的答案，不正确）',' (your answer, incorrect)'))}
   b.onclick=()=>{selected[index]=i;persist();render();$('feedback').focus()};$('answers').append(b)});
  $('feedback').tabIndex=-1;$('feedback').textContent=answered?tr(selected[index]===right?'回答正确。':'还差一点。',selected[index]===right?'Correct. ':'Not quite. ')+tr(whyZh,whyEn):tr('先尝试作答，再查看解析。','Try an answer to reveal its explanation.');
  $('quiz-prev').disabled=index===0;$('quiz-next').disabled=index===q.length-1||!answered;
 }
 if(quiz){$('quiz-prev').onclick=()=>{index--;persist();render();$('question').focus()};
 $('quiz-next').onclick=()=>{index++;persist();render();$('question').focus()};
 $('quiz-restart').onclick=()=>{selected=Array(q.length).fill(null);index=0;persist();render();$('question').focus()};}
 function lang(){document.documentElement.lang=tr('zh-CN','en');labels.forEach(([el,zh,en])=>el.textContent=tr(zh,en));$('language').textContent=tr('EN','中');$('language').setAttribute('aria-label',tr('Switch to English','切换中文'));if(quiz)render();document.title=tr(document.body.dataset.titleZh,document.body.dataset.titleEn)+' · Light-Year Learn'}
 $('language').onclick=()=>{english=!english;LightYearLanguage.remember(tr('zh-CN','en'));lang()};lang();
})();

/* Load the local-only reading marker on published Learn pages; no course logic changes. */
if(location.protocol==='https:'&&location.hostname==='learn.light-year.space'){
  const marker=document.createElement('script');marker.src='/home/learn-reading.js';document.head.append(marker);
}

/* English's opt-in study folio. The shared commercial course controller,
   authored dialogue/lesson content and translated course links remain intact. */
(() => {
  const body=document.body, old=document.querySelector('header.ly-mast'), course=old?.querySelector('nav'), language=document.getElementById('language'),intro=document.querySelector('#main .english-hero>div:first-child,#main .en-page-head,#main .lesson-head>div');
  if(body.dataset.section!=='english'||!old||!course||!language||!intro||body.dataset.learnSky)return;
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
  if(footer){footer.className='shell library-footer';footer.innerHTML='<span>© <span class="library-copyright-year">'+new Date().getFullYear()+'</span> Isaac Cheney</span>'}
  const actions=document.createElement('div');actions.className='folio-sky-actions';
  actions.innerHTML='<button class="library-sky-toggle" id="library-sky-toggle" type="button" aria-pressed="false" hidden><svg aria-hidden="true" viewBox="0 0 16 16"><path class="sky-pause" d="M4 2h3v12H4zM9 2h3v12H9z"/><path class="sky-play" d="M4 2l10 6L4 14z"/></svg><span>暂停星光</span></button>';
  intro.append(actions);
  const motion=document.createElement('script');motion.src='/home/learn-sky.js?v=course-2';document.head.append(motion);
})();
