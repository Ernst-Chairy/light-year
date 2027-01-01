(() => {
'use strict';
const form=document.querySelector('#bridge-form'), table=document.querySelector('#bridge-inputs');
if(!form||!table)return;
const source=Object.fromEntries([...table.querySelectorAll('tr[data-key]')].map(row=>[row.dataset.key,[...row.querySelectorAll('td[data-raw]')].map(cell=>Number(cell.dataset.raw))]));
const [v0,v1]=source.gmv,[r0,r1]=source.revenue,[g0,g1]=source.gross,[o0,o1]=source.op,k0=r0/v0,k1=r1/v1;
const expected={gmv:[(v1/v0-1)*100,.0200001],revenue:[(r1/r0-1)*100,.0200001],ratio:[(k1-k0)*10000,.0200001],volume:[(v1-v0)*(k0+k1)/2,1.0000001],mix:[(k1-k0)*(v0+v1)/2,1.0000001],margin:[(g1/r1-g0/r0)*10000,.0200001],op:[o1-o0,1.0000001]};
const ids=[...Object.keys(expected),'meaning'];
const t=(zh,en)=>document.documentElement.lang==='en'?en:zh;
let checked=false;
function render(){
 let correct=0,answered=0;
 for(const id of ids){
  const input=document.querySelector('#q-'+id),feedback=document.querySelector('#f-'+id);let status='';
  if(checked){
   const value=id==='meaning'?(input.querySelector('input:checked')?.value||''):input.value;
   if(!value.trim())status='empty';else{answered++;status=id==='meaning'?(value==='identity'?'correct':'retry'):(Number.isFinite(input.valueAsNumber)&&Math.abs(input.valueAsNumber-expected[id][0])<=expected[id][1]?'correct':'retry')}
  }
  if(status==='correct')correct++;
  input.removeAttribute('aria-invalid');if(status==='retry')input.setAttribute('aria-invalid','true');
  feedback.dataset.result=status;
  feedback.textContent=status==='correct'?t('正确','Correct'):status==='retry'?t('请检查口径、单位或符号；可展开推导。','Recheck basis, unit or sign; the worked solution is below.'):status==='empty'?t('尚未作答','Not answered yet'):'';
 }
 document.querySelector('#bridge-score').textContent=checked?t('正确 '+correct+' / '+ids.length+'；已答 '+answered,'Correct '+correct+' / '+ids.length+'; answered '+answered):'';
}
form.addEventListener('submit',e=>{e.preventDefault();checked=true;render()});
document.querySelector('#bridge-check').addEventListener('click',()=>{checked=true;render()});
form.addEventListener('input',()=>{if(checked)render()});
form.addEventListener('reset',()=>{checked=false;queueMicrotask(render)});
new MutationObserver(render).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
render();
})();
