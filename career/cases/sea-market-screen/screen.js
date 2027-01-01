(() => {
'use strict';
const table=document.querySelector('#sea-data'),gate=document.querySelector('#sea-gate'),quiz=document.querySelector('#sea-quiz');
if(!table||!gate||!quiz)return;
const records=[...table.querySelectorAll('tbody tr')].map(row=>{
 const a=Number(row.dataset.v21),b=Number(row.dataset.v25),p=Number(row.dataset.port24);
 return {id:row.dataset.iso,row,a:a/1e9,b:b/1e9,port:p/1e6,missing:row.dataset.port25==='',growth:(Math.pow(b/a,.25)-1)*100}
});
const t=(zh,en)=>document.documentElement.lang==='en'?en:zh,byId=id=>records.find(r=>r.id===id);
const name=r=>r.row.querySelector('th').textContent,el=(tag,cls,text)=>{const e=document.createElement(tag);if(cls)e.className=cls;if(text)e.textContent=text;return e};
const scale=document.querySelector('#sea-scale'),growth=document.querySelector('#sea-growth'),port=document.querySelector('#sea-port');
const presets={balanced:['100','4','10'],growth:['100','6','10'],scale:['150','4','10'],logistics:['100','4','25']};
function screen(){
 const threshold=[Number(scale.value),growth.value==='none'?-Infinity:Number(growth.value),Number(port.value)];
 const result=document.querySelector('#sea-results'),pass=[];result.replaceChildren();
 for(const r of records){
  const misses=[];if(r.b<threshold[0])misses.push(t('规模','scale'));if(r.growth<threshold[1])misses.push(t('成长','growth'));if(r.port<threshold[2])misses.push(t('物流','port activity'));
  const yes=!misses.length;if(yes)pass.push(r.id);
  const line=el('article','sea-result-row');line.dataset.iso=r.id;line.dataset.pass=String(yes);
  line.append(el('h3','',name(r)),el('span','sea-result-status',yes?t('通过尽调筛选','Diligence candidate'):t('未达：','Below: ')+misses.join(t('、',', '))),el('p','sea-result-metrics',t('规模 ','Scale ')+r.b.toFixed(2)+t('十亿 · 成长 ','bn · Growth ')+r.growth.toFixed(2)+'%'+t(' · 港口 ',' · Port ')+r.port.toFixed(2)+t('百万TEU','m TEU')));
  result.append(line)
 }
 const summary=document.querySelector('#sea-shortlist');summary.textContent=pass.length?t('符合假设筛选 '+pass.length+' / 5：','Meets the illustrative screen '+pass.length+' / 5: ')+pass.map(id=>name(byId(id))).join(t('、',', ')):t('0 / 5：没有市场同时满足所有阈值。','0 / 5: no market meets every minimum.');
}
for(const x of [scale,growth,port])x.addEventListener('change',screen);
for(const btn of document.querySelectorAll('[data-preset]'))btn.addEventListener('click',()=>{[scale.value,growth.value,port.value]=presets[btn.dataset.preset];screen()});
gate.addEventListener('submit',e=>e.preventDefault());
const frontier=records.filter(a=>!records.some(b=>b.id!==a.id&&b.b>=a.b&&b.growth>=a.growth&&(b.b>a.b||b.growth>a.growth))).map(r=>r.id).join(',');
const expected={cagr:[byId('VNM').growth,.020001],scale:[byId('IDN').b/byId('VNM').b,.020001],missing:[records.filter(r=>r.missing).length,0],import:[186/455.01*100,.020001],frontier:[frontier],decision:['diligence']};
let checked=false;function verify(){
 let correct=0,answered=0;for(const [key,[answer,tol]] of Object.entries(expected)){
  const input=document.querySelector('#sea-q-'+key),feedback=document.querySelector('#sea-f-'+key),radio=tol===undefined;
  const val=radio?(input.querySelector('input:checked')?.value||''):input.value;let status='';
  if(checked){if(!val.trim())status='empty';else{answered++;status=radio?(val===answer?'correct':'retry'):(Number.isFinite(input.valueAsNumber)&&Math.abs(input.valueAsNumber-answer)<=tol?'correct':'retry')}}
  if(status==='correct')correct++;feedback.dataset.result=status;
  input.removeAttribute('aria-invalid');if(status==='retry')input.setAttribute('aria-invalid','true');
  feedback.textContent=status==='correct'?t('正确','Correct'):status==='empty'?t('尚未作答','Not answered yet'):status==='retry'?t('复核定义、口径与证据边界。','Recheck the definition, units and evidence boundary.'):'';
 }
 document.querySelector('#sea-score').textContent=checked?t('正确 '+correct+' / 6；已答 '+answered,'Correct '+correct+' / 6; answered '+answered):'';
}
quiz.addEventListener('submit',e=>{e.preventDefault();checked=true;verify()});document.querySelector('#sea-check').addEventListener('click',()=>{checked=true;verify()});
quiz.addEventListener('input',()=>{if(checked)verify()});quiz.addEventListener('reset',()=>{checked=false;queueMicrotask(verify)});
new MutationObserver(()=>{screen();verify()}).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});screen();verify();
})();
