(() => {
 'use strict';
 const $=id=>document.getElementById(id), storage='light-year.japanese.v1';
 const read=(k,d)=>{try{return JSON.parse(localStorage.getItem(k))??d}catch{return d}};
 const save=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch{}};
 let english=false;try{english=localStorage.getItem('light-year.language')==='en'}catch{}
 const tr=(zh,en)=>english?en:zh;
 const labels=[...document.querySelectorAll('[data-en]')].map(el=>[el,el.textContent,el.dataset.en]);
 const hira=['あいうえお','かきくけこ','さしすせそ','たちつてと','なにぬねの','はひふへほ','まみむめも','や ゆ よ','らりるれろ','わ   を','ん    '];
 const kata=['アイウエオ','カキクケコ','サシスセソ','タチツテト','ナニヌネノ','ハヒフヘホ','マミムメモ','ヤ ユ ヨ','ラリルレロ','ワ   ヲ','ン    '];
 const roma=['a i u e o','ka ki ku ke ko','sa shi su se so','ta chi tsu te to','na ni nu ne no','ha hi fu he ho','ma mi mu me mo','ya - yu - yo','ra ri ru re ro','wa - - - o','n - - - -'];
 let script='hira',showRoma=true;
 function kana(){const grid=$('kana-grid');grid.replaceChildren();grid.classList.toggle('hide-romaji',!showRoma); const rows=script==='hira'?hira:kata;
 rows.forEach((row,i)=>[...row].forEach((char,j)=>{const cell=document.createElement('div');cell.className='kana-cell'+(char===' '?' empty':'');if(char===' '){cell.setAttribute('aria-hidden','true')}else{const b=document.createElement('b');b.lang='ja';b.textContent=char;const small=document.createElement('small');small.textContent=roma[i].split(' ')[j];cell.append(b,small)}grid.append(cell)}));$('kana-hira').setAttribute('aria-pressed',script==='hira');$('kana-kata').setAttribute('aria-pressed',script==='kata');$('kana-romaji').setAttribute('aria-pressed',showRoma);}
 $('kana-hira').onclick=()=>{script='hira';kana()};$('kana-kata').onclick=()=>{script='kata';kana()};$('kana-romaji').onclick=()=>{showRoma=!showRoma;kana()};
 // Original questions, each choice is Japanese or romanisation; all explanations are bilingual.
 const q=[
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
 // State is validated before using data restored from storage.
 const old=read(storage,{});let selected=Array(q.length).fill(null);if(Array.isArray(old?.answers)&&old.answers.length===q.length){selected=old.answers.map(v=>Number.isInteger(v)&&v>=0&&v<4?v:null)}let index=Number.isInteger(old?.index)&&old.index>=0&&old.index<q.length?old.index:0;
 function persist(){save(storage,{answers:selected,index})}
 function render(){const [zh,en,opts,right,whyZh,whyEn]=q[index];const answered=selected[index]!==null;const done=selected.filter(v=>v!==null).length;const score=selected.filter((v,i)=>v===q[i][3]).length;
 $('quiz-count').textContent=tr(`第 ${index+1} / ${q.length} 题 · 已答 ${done}`,`Question ${index+1} / ${q.length} · ${done} answered`);$('quiz-score').textContent=tr(`答对 ${score} 题`,`Correct: ${score}`);$('quiz-progress').value=done;$('question').textContent=tr(zh,en);$('answers').replaceChildren();opts.forEach((option,i)=>{let b=document.createElement('button');b.type='button';const meanings=option.split(' / ');b.textContent=meanings.length===2?tr(meanings[1],meanings[0]):option;if(meanings.length===1&&/[\u3040-\u30ff\u3400-\u9fff]/.test(option))b.lang='ja';b.disabled=answered;if(answered&&i===right)b.classList.add('correct');if(answered&&i===selected[index]&&i!==right)b.classList.add('incorrect');b.onclick=()=>{selected[index]=i;persist();render()};$('answers').append(b)});
 $('feedback').textContent=answered?tr(selected[index]===right?'回答正确。':'还差一点。',selected[index]===right?'Correct. ':'Not quite. ')+tr(whyZh,whyEn):tr('先尝试作答，再查看解析。','Try an answer to reveal its explanation.');$('quiz-prev').disabled=index===0;$('quiz-next').disabled=index===q.length-1||!answered;}
 $('quiz-prev').onclick=()=>{index--;persist();render()};$('quiz-next').onclick=()=>{index++;persist();render()};$('quiz-restart').onclick=()=>{selected=Array(q.length).fill(null);index=0;persist();render()};
 function lang(){document.documentElement.lang=tr('zh-CN','en');labels.forEach(([el,zh,en])=>el.textContent=tr(zh,en));$('language').textContent=tr('EN','中');$('language').setAttribute('aria-label',tr('Switch to English','切换中文'));render();}
 $('language').onclick=()=>{english=!english;try{localStorage.setItem('light-year.language',document.documentElement.lang=tr('zh-CN','en'))}catch{}lang()};kana();lang();
})();
