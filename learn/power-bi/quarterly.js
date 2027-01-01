(() => {
 'use strict';
 const select=document.getElementById('bi-quarter-select');
 if(!select)return;
 const data=JSON.parse(document.getElementById('bi-quarter-data').textContent);
 const find=period=>data.find(r=>r.period===period);
 const $=id=>document.getElementById(id),set=(id,v)=>{$('bi-q-'+id).textContent=v;};
 function fmt(n){return n===null?'—':Number(n).toLocaleString('en-US')}
 const pct=n=>n===null?'—':(100*n).toFixed(2)+'%';
 const ratio=(a,b)=>b===0?null:a/b;
 function render(){
  const r=find(select.value);if(!r)return;
  const old=find((Number(r.period.slice(0,4))-1)+r.period.slice(4));
  const rev=Number(r.revenue),gross=Number(r.gross_profit),op=Number(r.operating_profit);
  const prev=old?Number(old.revenue):null,gm=ratio(gross,rev),priorMargin=old?ratio(Number(old.gross_profit),prev):null;
  set('revenue',fmt(rev));set('prior',fmt(prev));set('yoy',pct(prev===null?null:ratio(rev-prev,prev)));
  set('margin',pct(gm));set('opmargin',pct(ratio(op,rev)));set('delta',gm===null||priorMargin===null?'—':((gm-priorMargin)>0?'+':'')+(100*(gm-priorMargin)).toFixed(2));
  const bars=$('bi-quarter-bars');bars.replaceChildren();
  for(const row of [old,r]) {
   const wrap=document.createElement('div');wrap.className='bi-quarter-row';
   const p=document.createElement('strong');p.textContent=row?row.period:(Number(r.period.slice(0,4))-1)+r.period.slice(4);wrap.append(p);
   const track=document.createElement('div');track.className='bi-track '+(row===r?'forecast':'budget');track.setAttribute('aria-hidden','true');
   if(row){const i=document.createElement('i');i.style.width=(Number(row.revenue)/400000*100)+'%';track.append(i)}
   wrap.append(track);const num=document.createElement('span');num.textContent=row?fmt(row.revenue):'—';wrap.append(num);bars.append(wrap);
  }
  const url=new URL(r.source_url);if(url.protocol==='https:'&&url.hostname==='investors.global-e.com')$('bi-q-source').href=url.href;
 }
 select.addEventListener('change',render);render();
})();
