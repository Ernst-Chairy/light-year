(() => {
'use strict';
const list=document.getElementById('job-list');
if(!list)return;
const cards=Array.from(list.querySelectorAll('.job-card'));
const search=document.getElementById('job-search'),cat=document.getElementById('job-cat'),state=document.getElementById('job-state'),order=document.getElementById('job-order');
const count=document.getElementById('job-count'),empty=document.getElementById('job-empty');
const labels={open:['见投递入口','Apply shown'],verify:['开放待核','Availability unconfirmed'],closed:['已结束／归档','Ended / archived']};
function today(){const parts=new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Shanghai',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(new Date());const val=x=>parts.find(p=>p.type===x).value;return val('year')+'-'+val('month')+'-'+val('day')}
function effective(card){return card.dataset.state==='closed'||(card.dataset.deadline&&card.dataset.deadline<today())?'closed':card.dataset.state}
function update(){
 const en=document.documentElement.lang==='en',q=search.value.trim().toLocaleLowerCase();
 const ordered=[...cards].sort((a,b)=>order.value==='recent'?b.dataset.checked.localeCompare(a.dataset.checked)||a.id.localeCompare(b.id):(a.dataset.deadline||'9999').localeCompare(b.dataset.deadline||'9999')||a.id.localeCompare(b.id));
 let visible=0;
 for(const card of ordered){
   const status=effective(card);card.dataset.effective=status;
   card.querySelector('.job-status').textContent=labels[status][en?1:0];
   const statusMatch=state.value==='all'||(state.value==='current'?status!=='closed':status===state.value);
   const categoryMatch=cat.value==='all'||card.dataset.cat===cat.value;
   const searchMatch=!q||card.dataset.search.toLocaleLowerCase().includes(q);
   card.hidden=!(statusMatch&&categoryMatch&&searchMatch);
   if(!card.hidden)visible++;
   list.append(card);
 }
 count.textContent=en?visible+' of '+cards.length+' leads':visible+' / '+cards.length+' 条线索';
 empty.hidden=visible!==0;
}
for(const el of [search,cat,state,order])el.addEventListener(el===search?'input':'change',update);
document.getElementById('reset-jobs').addEventListener('click',()=>{search.value='';cat.value='all';state.value='current';order.value='deadline';update();search.focus()});
new MutationObserver(update).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
update();
})();
