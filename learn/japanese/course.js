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
 const $=id=>document.getElementById(id);
 const quiz=$('quiz'), hasKana=Boolean($('kana-grid')), grammar=quiz?.dataset.quiz==='grammar';
 const storage=grammar?'light-year.japanese.grammar.v1':'light-year.japanese.v1';
 // Preserve the original root bookmarks at their new independent pages.
 if(document.body.dataset.jpPage==='home'){
  const bookmarks={'#kana':['kana/','#kana'],'#kana-grid':['kana/','#kana-grid'],'#kana-hira':['kana/','#kana-hira'],'#kana-kata':['kana/','#kana-kata'],'#kana-romaji':['kana/','#kana-romaji'],'#lessons':['lessons/',''],'#practice':['practice/','#practice'],'#quiz':['practice/','#quiz'],'#path':['roadmap/','#path']};
  const target=bookmarks[location.hash];
  if(target){const prefix=location.hostname==='learn.light-year.space'?'/japanese/':'/learn/japanese/';location.replace(prefix+target[0]+target[1]);return}
 }
 const read=(k,d)=>{try{return JSON.parse(localStorage.getItem(k))??d}catch{return d}};
 const save=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch{}};
 let english=LightYearLanguage.read()==='en';
 const tr=(zh,en)=>english?en:zh;
 const labels=[...document.querySelectorAll('[data-en]')].map(el=>[el,el.textContent,el.dataset.en]);
 const hira=['あいうえお','かきくけこ','さしすせそ','たちつてと','なにぬねの','はひふへほ','まみむめも','や ゆ よ','らりるれろ','わ   を','ん    '];
 const kata=['アイウエオ','カキクケコ','サシスセソ','タチツテト','ナニヌネノ','ハヒフヘホ','マミムメモ','ヤ ユ ヨ','ラリルレロ','ワ   ヲ','ン    '];
 const roma=['a i u e o','ka ki ku ke ko','sa shi su se so','ta chi tsu te to','na ni nu ne no','ha hi fu he ho','ma mi mu me mo','ya - yu - yo','ra ri ru re ro','wa - - - o','n - - - -'];
 let script='hira',showRoma=true;
 function kana(){const grid=$('kana-grid');grid.replaceChildren();grid.classList.toggle('hide-romaji',!showRoma); const rows=script==='hira'?hira:kata;
 rows.forEach((row,i)=>[...row].forEach((char,j)=>{const cell=document.createElement('div');cell.className='kana-cell'+(char===' '?' empty':'');if(char===' '){cell.setAttribute('aria-hidden','true')}else{const b=document.createElement('b');b.lang='ja';b.textContent=char;const small=document.createElement('small');small.textContent=roma[i].split(' ')[j];cell.append(b,small)}grid.append(cell)}));$('kana-hira').setAttribute('aria-pressed',script==='hira');$('kana-kata').setAttribute('aria-pressed',script==='kata');$('kana-romaji').setAttribute('aria-pressed',showRoma);}
 if(hasKana){$('kana-hira').onclick=()=>{script='hira';kana()};$('kana-kata').onclick=()=>{script='kata';kana()};$('kana-romaji').onclick=()=>{showRoma=!showRoma;kana()};}
 // Original questions, each choice is Japanese or romanisation; all explanations are bilingual.
 const starterQuestions=[
 ['哪一个假名读 shi？','Which kana is read shi?',['さ','し','す','せ'],1,'し 对应 shi，而 さ、す、せ 分别为 sa、su、se。','し is shi; さ, す and せ are sa, su and se.'],
 ['哪一个是平假名「つ」的片假名？','Which katakana corresponds to つ?',['テ','チ','ツ','ト'],2,'つ 与 ツ 对应同一音拍 tsu。','つ and ツ represent the same mora, tsu.'],
 ['片假名「フ」的惯用罗马字是什么？','What is the conventional romanisation of フ?',['fu','ho','ha','he'],0,'フ 与 ふ 对应 fu，不要按英文 f 的发音直接套用。','フ corresponds to ふ, conventionally written fu; its pronunciation differs from English f.'],
 ['こんにちは 最后的 は 怎样读？','How is the final は in こんにちは pronounced?',['ha','na','ka','wa'],3,'固定问候语里这里的 は 读 wa。','In this set greeting, は is pronounced wa.'],
 ['上午第一次见到老师，哪句最合适？','You meet your teacher for the first time that morning. Which greeting fits?',['おはようございます。','こんばんは。','おやすみなさい。','いただきます。'],0,'面对老师，上午用礼貌的 おはようございます。','Use the polite morning greeting おはようございます with a teacher.'],
 ['同事帮你找到了遗失的书，怎样礼貌道谢？','A colleague found your lost book. How do you thank them politely?',['はじめまして。','ありがとうございます。','こんばんは。','わかりません。'],1,'ありがとうございます 是礼貌致谢表达。','ありがとうございます is a polite expression of thanks.'],
 ['「我是美奈」应该怎么说？','Which sentence means “I’m Mina”?',['ミナが好きです。','ミナですか。','わたしはミナです。','ミナも本です。'],2,'わたしは 标记主题，ミナです 表示身份。','わたしは introduces the topic; ミナです states the identity.'],
 ['「本が好きです」表达什么意思？','Which meaning matches 本が好きです?',['I am a book. / 我是书。','I have a book. / 我有一本书。','Is this a book? / 这是书吗？','I like books. / 我喜欢书。'],3,'N が好きです 表达对 N 的喜爱。','N が好きです expresses liking N.'],
 ['朋友说「本が好きです」，你也喜欢书，可以怎样回答？','A friend says 本が好きです; you like books too. What can you say?',['わたしも本が好きです。','本ですか。','本がわかりません。','わたしは本です。'],0,'も 表示「也」，将自己加入同一陈述。','も means “also” and adds you to the same statement.'],
 ['你没有听懂对方的话，哪句最直接表达这个意思？','You did not understand the other person. Which phrase says so directly?',['ありがとうございます。','よくわかりません。','おはようございます。','よろしくお願いします。'],1,'よくわかりません 表示不太明白。','よくわかりません means “I don’t quite understand.”'],
 ['你希望对方重复一次，哪句最适合？','You want someone to repeat what they said. Which request fits?',['わたしもです。','本が好きです。','もう一度、お願いします。','はじめまして。'],2,'もう一度 表示再一次，お願いします 是礼貌请求。','もう一度 means “once more”; お願いします makes it a polite request.'],
 ['对方语速太快，你希望对方慢点说。哪句最合适？','The speaker is too fast. Which phrase asks them to slow down?',['おはようございます。','ありがとうございます。','もう一度、お願いします。','ゆっくり話してください。'],3,'ゆっくり 表示慢慢地，話してください 请求对方讲话。','ゆっくり means “slowly”, and 話してください asks someone to speak.']
 ];
 const grammarQuestions=[
 ['选出表示「在咖啡店喝茶」的动作地点助词：カフェ＿お茶を飲みます。','Which particle marks the location of the action? カフェ＿お茶を飲みます。',['を','に','で','が'],2,'喝茶这个动作发生在咖啡店，所以用 で。','The cafe is where the drinking takes place, so use で.'],
 ['说「买一本书」时，动作对象「本」后面接：本＿買います。','Which particle marks the thing being bought? 本＿買います。',['を','で','へ','から'],0,'本是「买」的直接对象，用 を。','The book is the direct object of buying, so use を.'],
 ['「七点起床」的具体钟点后，选择最合适的助词：7時＿起きます。','Choose the particle for a specific clock time: 7時＿起きます。',['を','に','で','が'],1,'具体时点常用 に。这里七点是起床的时点。','に marks the specific time at which you get up.'],
 ['「去车站」时，在以下四个选项中选择目的地助词：駅＿行きます。','Of these four choices, which marks the destination? 駅＿行きます。',['が','を','で','に'],3,'駅 是移动目的地，选择 に；へ 也可用，但不在选项中。','駅 is the destination; select に. へ is also possible, but is not one of the choices.'],
 ['「昨天去了公司」应怎样说？','Which means “I went to the office yesterday”?',['昨日、会社に行きます。','昨日、会社に行きました。','昨日、会社に行きません。','昨日、会社に行きませんでした。'],1,'昨天发生且肯定，使用 行き + ました。','The action happened yesterday: 行き + ました.'],
 ['「明天不喝咖啡」应怎样说？','Which means “I will not drink coffee tomorrow”?',['明日、コーヒーを飲みました。','明日、コーヒーを飲みます。','明日、コーヒーを飲みません。','明日、コーヒーを飲みませんでした。'],2,'明日 表示将来，否定用 ません。日语无需独立将来词尾。','明日 gives the future context; ません is the non-past negative.'],
 ['把「勉強します」变成过去否定。','Change 勉強します to its polite past negative.',['勉強しました','勉強しません','勉強する','勉強しませんでした'],3,'する 的礼貌形词干是 し；过去否定接 ませんでした。','The polite stem of する is し; add ませんでした for the past negative.'],
 ['哪一个是 来る（くる）的正确礼貌非过去肯定形和读音？','Which is the correct polite non-past affirmative of 来る（くる）, including its reading?',['来ます（きます）','来ります（くります）','来ます（くます）','来ました（きました）'],0,'来る 为不规则动词：来ます 读 きます。来ました 是过去形。','来る is irregular: 来ます is read きます. 来ました is past.']
 ];
 const q=grammar?grammarQuestions:starterQuestions;
 // State is validated before using data restored from storage.
 const old=read(storage,{});let selected=Array(q.length).fill(null);if(Array.isArray(old?.answers)&&old.answers.length===q.length){selected=old.answers.map(v=>Number.isInteger(v)&&v>=0&&v<4?v:null)}let index=Number.isInteger(old?.index)&&old.index>=0&&old.index<q.length?old.index:0;
 function persist(){save(storage,{answers:selected,index})}
 function render(){const [zh,en,opts,right,whyZh,whyEn]=q[index];const answered=selected[index]!==null;const done=selected.filter(v=>v!==null).length;const score=selected.filter((v,i)=>v===q[i][3]).length;
 $('quiz-count').textContent=tr(`第 ${index+1} / ${q.length} 题 · 已答 ${done}`,`Question ${index+1} / ${q.length} · ${done} answered`);$('quiz-score').textContent=tr(`答对 ${score} 题`,`Correct: ${score}`);$('quiz-progress').value=done;$('question').textContent=tr(zh,en);$('answers').replaceChildren();opts.forEach((option,i)=>{let b=document.createElement('button');b.type='button';const meanings=option.split(' / ');b.textContent=meanings.length===2?tr(meanings[1],meanings[0]):option;if(meanings.length===1&&/[\u3040-\u30ff\u3400-\u9fff]/.test(option))b.lang='ja';b.disabled=answered;if(answered&&i===right)b.classList.add('correct');if(answered&&i===selected[index]&&i!==right)b.classList.add('incorrect');b.onclick=()=>{selected[index]=i;persist();render()};$('answers').append(b)});
 $('feedback').textContent=answered?tr(selected[index]===right?'回答正确。':'还差一点。',selected[index]===right?'Correct. ':'Not quite. ')+tr(whyZh,whyEn):tr('先尝试作答，再查看解析。','Try an answer to reveal its explanation.');$('quiz-prev').disabled=index===0;$('quiz-next').disabled=index===q.length-1||!answered;}
 if(quiz){$('quiz-progress').max=q.length;$('quiz-prev').onclick=()=>{index--;persist();render()};$('quiz-next').onclick=()=>{index++;persist();render()};$('quiz-restart').onclick=()=>{selected=Array(q.length).fill(null);index=0;persist();render()};}
 function lang(){document.documentElement.lang=tr('zh-CN','en');labels.forEach(([el,zh,en])=>el.textContent=tr(zh,en));$('language').textContent=tr('EN','中');$('language').setAttribute('aria-label',tr('Switch to English','切换中文'));if(quiz)render(); document.title=tr(document.body.dataset.titleZh,document.body.dataset.titleEn)+' · Light-Year Learn';}
 $('language').onclick=()=>{english=!english;LightYearLanguage.remember(tr('zh-CN','en'));lang()};if(hasKana)kana();lang();
})();

// Original time-recognition practice, independent of both saved quizzes.
(() => {
 'use strict';
 const root=document.getElementById('schedule-drill');if(!root)return;
 const $=id=>document.getElementById(id),tr=(zh,en)=>document.documentElement.lang==='en'?en:zh;
 const items=[
 {ja:'午後四時半に日本語の授業が始まります。',kana:'ごごよじはんに にほんごのじゅぎょうが はじまります。',ask:['几点开始上日语课？','When does Japanese class begin?'],options:['04:30','16:30','16:00','14:30'],right:1,why:['午後＝下午，四時半＝4:30，因此是16:30。','午後 means p.m.; 四時半 is half past four, so 16:30.']},
 {ja:'午前九時十五分に駅に着きます。',kana:'ごぜんくじじゅうごふんに えきにつきます。',ask:['几点到达车站？','When do they arrive at the station?'],options:['09:50','19:15','09:15','07:15'],right:2,why:['午前九時十五分是上午9:15；两个 に 分别标时点和目的地。','午前九時十五分 is 9:15 a.m.; the two に particles mark the time and destination.']},
 {ja:'午後七時から八時まで本を読みます。',kana:'ごごしちじから はちじまで ほんをよみます。',ask:['读书的时间段是？','When is the reading session?'],options:['19:00–20:00','07:00–08:00','19:00–21:00','20:00–21:00'],right:0,why:['午後七時から → 从19:00；八時まで → 到20:00。','午後七時から begins at 19:00; 八時まで ends at 20:00.']},
 {ja:'午前六時五分に起きます。',kana:'ごぜんろくじごふんに おきます。',ask:['几点起床？','When do they get up?'],options:['06:50','05:06','18:05','06:05'],right:3,why:['六時五分读ろくじごふん；午前为上午。','六時五分 is read ろくじごふん, and 午前 means a.m.']},
 {ja:'午後九時四十五分に寝ます。',kana:'ごごくじよんじゅうごふんに ねます。',ask:['几点睡觉？','When do they go to bed?'],options:['09:45','21:45','21:15','19:45'],right:1,why:['午後九時四十五分是晚上九点四十五；不是上午。','午後九時四十五分 is quarter to ten in the evening, or 21:45.']},
 {ja:'午後一時から二時半まで会議です。',kana:'ごごいちじから にじはんまで かいぎです。',ask:['会议的时间段是？','When is the meeting?'],options:['01:00–02:30','13:30–14:00','13:00–14:30','14:00–15:30'],right:2,why:['午後一時开始，二時半结束，持续1小时30分钟。','The meeting starts at 1 p.m. and ends at 2:30 p.m., lasting 90 minutes.']}
 ];
 let i=0,chosen=null,revealed=false,played=false,utterance=null,error=false;
 const synth=()=>window.speechSynthesis;
 function japaneseVoice(){try{return synth()?.getVoices().find(v=>/^ja(?:[-_]|$)/i.test(v.lang))||null}catch{return null}}
 function voiceStatus(){
  const v=japaneseVoice();
  $('sch-voice').textContent=error?tr('播放失败。请选择查看原句，或使用下方官方音频。','Playback failed. Reveal the sentence or use the official audio below.'):v?tr('检测到设备日语语音；音质取决于设备。','Japanese device voice detected; quality depends on your device.'):tr('尚未检测到日语语音；可查看原句做阅读练习，或听官方音频。','No Japanese voice detected yet; reveal the sentence for reading practice or try the official audio.');
 }
 function render(){
  const x=items[i];
  $('sch-count').textContent=tr(`第 ${i+1} / ${items.length} 题`,`Question ${i+1} / ${items.length}`);
  $('sch-task').textContent=tr(...x.ask);
  $('sch-transcript').hidden=!revealed&&chosen===null;
  $('sch-ja').textContent=x.ja;$('sch-kana').textContent=x.kana;
  $('sch-options').replaceChildren(...x.options.map((opt,j)=>{
    const b=document.createElement('button');b.type='button';b.textContent=opt;b.disabled=chosen!==null||(!revealed&&!played);
    if(chosen!==null&&j===x.right)b.className='correct';
    if(chosen===j&&j!==x.right)b.className='incorrect';
    b.onclick=()=>{chosen=j;render()};return b;
  }));
  $('sch-feedback').textContent=chosen!==null?tr(chosen===x.right?'回答正确。':'还差一点。',chosen===x.right?'Correct. ':'Not quite. ')+tr(...x.why):revealed?tr('现在按原句阅读并作答。','Read the revealed sentence, then answer.'):played?tr('听后选择时间；可以重听。','Choose the time after listening; replay if needed.'):tr('先播放或查看原句，再选择。','Play or reveal the sentence before choosing.');
  $('sch-next').disabled=chosen===null||i===items.length-1;
  $('sch-reveal').disabled=revealed||chosen!==null;
  voiceStatus();
 }
 function stop(){try{synth()?.cancel()}catch{}utterance=null}
 $('sch-play').onclick=()=>{
  stop();error=false;const v=japaneseVoice();
  if(!v||typeof SpeechSynthesisUtterance!=='function'){voiceStatus();return;}
  try{
   const u=new SpeechSynthesisUtterance(items[i].ja);utterance=u;u.lang='ja-JP';u.voice=v;u.rate=Number($('sch-speed').value)||1;
   u.onstart=()=>{if(utterance===u){played=true;render()}};
   u.onerror=()=>{if(utterance===u){error=true;played=false;render()}};
   synth().speak(u);voiceStatus();
  }catch{error=true;render()}
 };
 $('sch-reveal').onclick=()=>{revealed=true;render()};
 $('sch-next').onclick=()=>{if(chosen===null||i===items.length-1)return;stop();i++;chosen=null;revealed=false;played=false;error=false;render()};
 $('sch-reset').onclick=()=>{stop();i=0;chosen=null;revealed=false;played=false;error=false;render()};
 try{synth()?.addEventListener('voiceschanged',voiceStatus)}catch{}
 $('language').addEventListener('click',render);addEventListener('pagehide',stop);
 render();
})();

/* Load the local-only reading marker on published Learn pages; no course logic changes. */
if(location.protocol==='https:'&&location.hostname==='learn.light-year.space'){
  const marker=document.createElement('script');marker.src='/home/learn-reading.js';document.head.append(marker);
}

/* Japanese's opt-in study folio. The shared commercial course controller,
   authored dialogue/lesson content and translated course links remain intact. */
(() => {
  const body=document.body, old=document.querySelector('header.ly-mast'), course=old?.querySelector('nav'), language=document.getElementById('language'),intro=document.querySelector('#main .jp-hero>div:first-child,#main .jp-page-head,#main .lesson-head>div');
  if(body.dataset.section!=='japanese'||!old||!course||!language||!intro||body.dataset.learnSky)return;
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
