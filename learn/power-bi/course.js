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
