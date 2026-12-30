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
(() => {
  'use strict';
  const data=document.getElementById('finance-data');
  if(!data)return;
  const cases=JSON.parse(data.textContent),select=document.getElementById('fin-case');
  const max=Math.max(...Object.values(cases).map(x=>x.summary.funding_gap));
  const fmt=new Intl.NumberFormat('en-US',{maximumFractionDigits:0});
  const render=()=>{
    const en=document.documentElement.lang==='en',c=cases[select.value],a=c.inputs[0],s=c.summary;
    const counts=c.inputs.map(x=>x.units).join(' / ');
    document.getElementById('fin-inputs').textContent=en?
      `Units: ${counts}; unit price ${fmt.format(a.price_usd)}; landed unit cost ${fmt.format(a.landed_cost_usd)}; collection lag ${a.collection_lag_months} month(s).`:
      `销量：${counts}；单价 ${fmt.format(a.price_usd)}；单位落地成本 ${fmt.format(a.landed_cost_usd)}；回款滞后 ${a.collection_lag_months} 月。`;
    for(const k of ['operating_profit','funding_gap','receivables'])document.getElementById('fin-'+k).textContent=fmt.format(s[k]);
    document.getElementById('fin-bars').replaceChildren(...c.rows.map(r=>{
      const row=document.createElement('div');row.className='fin-bar';
      const name=document.createElement('span');name.textContent='M'+r.month;
      const track=document.createElement('div');track.className='fin-track';
      const bar=document.createElement('div');bar.style.width=(max?Math.max(0,-r.cumulative_cash)/max*100:0)+'%';track.append(bar);
      const value=document.createElement('strong');value.textContent=fmt.format(r.cumulative_cash);row.append(name,track,value);return row;
    }));
    const cols=['month','units','revenue','operating_profit','receipts','cash_out','cumulative_cash','receivables'];
    document.getElementById('fin-rows').replaceChildren(...c.rows.map(r=>{
      const tr=document.createElement('tr');
      for(const k of cols){const td=document.createElement('td');td.textContent=fmt.format(r[k]);tr.append(td);}
      return tr;
    }));
  };
  select.addEventListener('change',render);
  document.getElementById('language').addEventListener('click',render);
  addEventListener('pageshow',render);addEventListener('storage',render);render();
})();
(() => {
  'use strict';
  const data=document.getElementById('wc-data');
  if (!data) return;
  const cases=JSON.parse(data.textContent), select=document.getElementById('wc-case');
  const fmt=n=>new Intl.NumberFormat('en-US',{maximumFractionDigits:0}).format(n);
  const get=id=>document.getElementById(id);
  const make=(tag,cls,content)=>{const el=document.createElement(tag);if(cls)el.className=cls;if(content!==undefined)el.textContent=content;return el};
  function render(){
    const en=document.documentElement.lang==='en',c=cases[select.value],s=c.summary,[lead,lag]=c.terms;
    get('wc-terms').textContent=en?`Stock received ${lead} month(s) before shipment; supplier paid ${lag} month(s) after arrival; customer settles one month after shipment.`:
      `提前${lead}月购入库存；采购入库后${lag}月付供应商；客户发货后1月付款。`;
    for(const k of ['profit','gap','cash_m6','peak_ap']) get('wc-'+k).textContent=fmt(s[k]);
    get('wc-bars').replaceChildren(...c.rows.map(r=>{
      const row=make('div','wc-bar'),track=make('div','wc-track'),bar=make('span',r.cash<0?'negative':'positive');
      bar.style.width=(Math.abs(r.cash)/71000*50)+'%';
      bar.style[r.cash<0?'right':'left']='50%';track.append(bar);
      row.append(make('span','', 'M'+r.month),track,make('strong','',fmt(r.cash)));return row;
    }));
    get('wc-balances').replaceChildren(...c.rows.map(r=>{
      const tr=make('tr');for(const k of ['month','cash','inventory','receivables','payables'])tr.append(make('td','',k==='month'?'M'+r.month:fmt(r[k])));return tr;
    }));
  }
  select.addEventListener('change',render);get('language').addEventListener('click',render);addEventListener('pageshow',render);addEventListener('storage',render);render();
})();
