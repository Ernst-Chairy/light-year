(() => {
  'use strict';
  const json=document.getElementById('market-data');
  if (!json) return;
  const {rows,metrics,country_zh}=JSON.parse(json.textContent);
  const year=document.getElementById('year'),metric=document.getElementById('metric'),bars=document.getElementById('bars');
  const render=()=>{
    const en=document.documentElement.lang==='en',m=metrics.find(x=>x.key===metric.value),y=Number(year.value);
    const list=rows.filter(r=>r.year===y).sort((a,b)=>b[m.key]-a[m.key]);
    const max=Math.max(...list.map(r=>r[m.key]));
    document.getElementById('metric-title').textContent=(en?m.en:m.zh)+' · '+y;
    document.getElementById('metric-unit').textContent=en?m.unit_en:m.unit_zh;
    const fmt=new Intl.NumberFormat(en?'en-US':'zh-CN',{minimumFractionDigits:m.places,maximumFractionDigits:m.places});
    bars.replaceChildren(...list.map(r=>{
      const row=document.createElement('div');row.className='bar-row';row.dataset.country=r.iso3;
      const name=document.createElement('span');name.className='bar-name';name.textContent=en?r.country:country_zh[r.iso3];
      const track=document.createElement('div');track.className='bar-track';const fill=document.createElement('div');fill.className='bar-fill';
      fill.style.width=(max>0?r[m.key]/max*100:0)+'%';track.append(fill);
      const value=document.createElement('strong');value.textContent=fmt.format(r[m.key]/m.scale);
      row.append(name,track,value);return row;
    }));
    for(const row of document.querySelectorAll('.market-table tr[data-year]'))row.hidden=Number(row.dataset.year)!==y;
    document.getElementById('chart-summary').textContent=en?'Four-country comparison ranked by this metric only; not a recommendation.':'四国比较，按所选指标降序；非综合推荐。';
  };
  year.addEventListener('change',render);metric.addEventListener('change',render);
  document.getElementById('language').addEventListener('click',render);
  window.addEventListener('pageshow',render);window.addEventListener('storage',render);
  render();
})();
