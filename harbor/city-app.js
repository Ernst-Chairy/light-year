(()=>{
'use strict';
const G=window.FogCity,{$,t,read,save,stamp}=window.LY;
const key='harbor.city99.v1';
const stored=read(key,null);
let s=G.restore(stored?.game)||G.initial(Math.floor(Date.now()/1000)>>>0);
let plan=Array.isArray(stored?.plan)&&G.validatePlan(s,stored.plan)?stored.plan:[];
let rate=Number.isInteger(stored?.rate)&&G.taxes[stored.rate]?stored.rate:s.rate;
let selected=G.sites.find(x=>x.id===stored?.selected)?.id||'old-quay',zoom=false,notice='';
const by=id=>G.sites.find(x=>x.id===id);
const n=val=>Number(val.toFixed(1)).toLocaleString(document.documentElement.lang,{maximumFractionDigits:1});
const signed=val=>(val>0?'+':'')+n(val);
const saveNow=()=>save(key,{game:G.persist(s),plan,rate,selected});
const allLevels=()=>G.validatePlan(s,plan)?.lv||s.levels;
function silhouette(type,level){
 // Original vector silhouettes, positioned relative to the map parcels.
 const l=Math.max(1,level),wide=8+4*l,height=6+3*l;
 let body='';
 if(type==='dock')body='<path d="M3 29h30v4H3zM8 29V13h2v16m13-16v16m-8-9h16l-6-6"/><path d="M10 21h5v8h-5m11-4h12v4H21"/>';
 else if(type==='home'||type==='clinic'||type==='grain')body='<path d="M6 31V19l10-9 10 9v12zM22 31V15l7-6 6 6v16z"/><path d="M12 23h4v5h-4m7-5h4v5h-4m8-6h3v4h-3"/>';
 else if(type==='water')body='<path d="M9 30V16h21v14zM13 16V8h13v8M12 12h15M4 31h32"/><path d="M15 22h9v7h-9"/>';
 else if(type==='beacon')body='<path d="M12 31h14l-4-19h-6zM13 12h13l-3-5h-7zM19 3v4M9 11l-5-3m24 3 5-3"/><circle cx="19" cy="10" r="2.3"/>';
 else if(type==='rail')body='<path d="M4 30h32M6 27l5-8h19l5 8zM15 19v-6h12v6M10 28v4m18-4v4"/><circle cx="13" cy="25" r="2"/>';
 else if(type==='garden')body='<path d="M7 31l3-13 4 13m5 0 4-19 5 19m-16-14 1 6m11-15 2 5"/><circle cx="10" cy="15" r="5"/><circle cx="23" cy="11" r="6"/>';
 else body='<path d="M4 31V20l8-6v6l8-6v6l9-6v17zM29 31V6h4v25M7 25h3v3H7m8-3h3v3h-3m8-3h3v3h-3"/>';
 let windows='';for(let i=0;i<l;i++)windows+='<circle class="lit" cx="'+(11+i*7)+'" cy="32" r="1.4"/>';
 return '<svg viewBox="0 0 40 40" aria-hidden="true"><g class="building">'+body+'</g>'+windows+'</svg>';
}
function renderMap(){
 const focus=document.activeElement?.dataset?.site;
 const lv=allLevels();
 $('#plots').innerHTML=G.sites.map(site=>{
  const level=s.levels[site.id],planned=plan.includes(site.id),locked=site.era>G.era(s.turn);
  const cls=planned?'planned':locked?'locked':level?'built':'vacant';
  return '<button type="button" class="plot '+cls+(selected===site.id?' selected':'')+'" style="--x:'+site.x+'%;--y:'+site.y+'%" data-site="'+site.id+'" aria-pressed="'+(selected===site.id)+'" aria-label="'+t(...site.name)+' · '+(locked?t('尚未开放','Locked'):t('等级 ','Level ')+lv[site.id])+'" title="'+t(...site.name)+'"><span class="plot-art level-'+lv[site.id]+'">'+silhouette(site.type,lv[site.id])+'</span><span class="plot-number">'+(locked?'·':lv[site.id]||'+')+'</span><span class="plot-label">'+t(...site.name)+'</span></button>';
 }).join('');
 $('#district-list').innerHTML=G.sites.map(site=>'<button type="button" class="district-link '+(selected===site.id?'selected':'')+'" data-site="'+site.id+'" aria-pressed="'+(selected===site.id)+'">'+t(...site.name)+' <small>'+(site.era>G.era(s.turn)?'·':lv[site.id]+'/3')+'</small></button>').join('');
 if(focus)document.querySelector('#plots [data-site="'+focus+'"]')?.focus({preventScroll:true});
}
function choose(id){
 if(!by(id))return;selected=id;notice='';saveNow();renderMap();renderDetail();
 const p=$('#plots [data-site="'+id+'"]');p?.classList.add('spark');
 setTimeout(()=>p?.classList.remove('spark'),650);
}
function renderDetail(){
 const site=by(selected),level=s.levels[site.id],pending=plan.includes(site.id),locked=site.era>G.era(s.turn),cost=G.cost(s,site.id),lv=level+(pending?1:0);
 $('#district-detail').innerHTML='<div class="district-heading">'+silhouette(site.type,lv)+'<div><h2>'+t(...site.name)+'</h2><p>'+t('等级 ','Level ')+lv+' / 3 '+(locked?'· '+t(...G.eraNames[site.era]):pending?'· '+t('规划中','Planned'):'')+'</p></div></div><p>'+t(...site.desc)+'</p><dl class="build-facts"><div><dt>'+t('下一级建设','Next level')+'</dt><dd>'+n(cost)+' '+t('千克朗','k crowns')+'</dd></div><div><dt>'+t('每级年维护','Upkeep per level')+'</dt><dd>'+n(site.maint)+' '+t('千克朗','k crowns')+'</dd></div></dl>';
 const button=$('#build');button.textContent=pending?t('撤销此处规划','Remove this plan'):level?t('升级地块','Upgrade site'):t('规划建设','Plan construction');
 button.disabled=s.status!=='active'||(!pending&&(locked||level>=3||plan.length>=G.MAX_BUILD||!G.validatePlan(s,[...plan,site.id])));
 $('#map-site-name').textContent=t(...site.name);
 $('#map-site-level').textContent=t('等级 ','Level ')+lv+'/3 · '+(locked?t('尚未开放','Locked'):pending?t('规划中','Planned'):level===3?t('已完成','Complete'):n(cost)+' '+t('千克朗','k crowns'));
 $('#map-build').textContent=button.textContent;$('#map-build').disabled=button.disabled;

 $('#build-hint').textContent=locked?t('待时代转换后开放。','Opens in a later era.'):level>=3?t('已达最高等级。','Fully developed.'):plan.length>=2&&!pending?t('本年两项建设已排满。','Two works are already planned.'):button.disabled&&!pending?t('资金不足或本局已结束。','Insufficient funds or charter ended.'):t('选中建设后，地图立即显示规划；推进年份时施工完成。','The map shows your plan; construction completes when the year advances.');
 $('#queue').innerHTML='<h3>'+t('本年规划','Works this year')+' · '+plan.length+'/2</h3>'+(plan.length?plan.map(id=>'<button type="button" data-remove="'+id+'">'+t(...by(id).name)+' · '+n(G.cost(s,id))+' ×</button>').join(''):'<p class="small">'+t('暂无规划。可保存资金。','No works planned. You may conserve reserves.')+'</p>');
}
function forecast(){
 let x=G.inspect(s,plan,rate);
 if(!x)x=s.log.at(-1)||G.inspect(G.initial(s.seed),[],1);
 const e=G.eventList.find(v=>v.id===x.event);
 $('#event').textContent=t(...e.name);$('#event-text').textContent=t(...e.text);
 $('#rates').innerHTML=G.taxes.map((v,i)=>'<button type="button" data-rate="'+i+'" aria-pressed="'+(rate===i)+'" '+(s.status!=='active'?'disabled':'')+'>'+t(...v.name)+'</button>').join('');
 $('#rate-note').textContent=[t('轻税增加商船需求、民心，但每艘收入较低。','Light duty attracts trade and morale but earns less per ship.'),t('均衡关税，保持基础需求与每船收入。','Balanced duty preserves base demand and receipts.'),t('重税提高每船税收，船队减少且民心承压。','Heavy duty raises revenue per ship but discourages trade and morale.')][rate];
 const pairs=[[t('商船／容量','Ships / capacity'),n(x.ships)+' / '+n(x.cap)],[t('税收及工业收入','Annual receipts'),signed(x.revenue)],[t('维护与民生支出','Upkeep & services'),'-'+n(x.upkeep)],[t('建设成本','Construction'),'-'+n(x.spend)],[t('预计国库','Treasury after year'),n(x.coins)+' ('+signed(x.coins-s.coins)+')'],[t('居民变动','Population change'),signed(x.growth)+'k'],[t('民心变动','Morale change'),signed(x.feeling)]];
 $('#projection').innerHTML=pairs.map(([k,v])=>'<div><dt>'+k+'</dt><dd>'+v+'</dd></div>').join('');
 $('#forecast-warning').textContent=x.crisis?t('警告：本年存在资金、粮食或公共服务风险，五年推进将在此暂停。','Warning: reserve, food or public-service pressure; five-year passage pauses here.'):t('本年预计可持续。长期增长仍需检查城市容量。','The projected year is sustainable; review capacity as population grows.');
 $('#forecast-warning').className=x.crisis?'warning':'small';
 const systems=[[t('住房','Housing'),x.homes,s.pop],[t('粮食','Food'),x.food,s.pop],[t('清水与医疗','Water & health'),x.services,s.pop],[t('就业','Employment'),x.jobs,s.pop],[t('船坞吞吐','Shipping'),x.cap,x.ships]];
 $('#systems').innerHTML=systems.map(([title,capacity,need])=>'<div class="system"><div><span>'+title+'</span><strong>'+n(need)+' / '+n(capacity)+'</strong></div><div class="sysbar" aria-label="'+title+'"><i class="'+(need>capacity?'bad':'')+'" style="width:'+Math.min(100,Math.round(need/Math.max(capacity,1)*100))+'%"></i></div></div>').join('');
}
function renderLedger(){
 if(!s.log.length){$('#history').innerHTML='<p class="empty-ledger">'+t('年鉴为空。第一年的钟声正等待你的决定。','The chronicle is empty. The first bell awaits your decision.')+'</p>';return}
 $('#history').innerHTML=[...s.log].reverse().map(x=>{
 const event=G.eventList.find(e=>e.id===x.event),works=x.plan.length?x.plan.map(id=>t(...by(id).name)).join(' · '):t('保留资金','Conserve reserves');
 return '<details class="ledger-row"><summary><b>'+x.year+'</b><span>'+t(...event.name)+' · '+works+'</span><strong>'+signed(x.net)+' <small>'+t('经营净额','net')+'</small></strong></summary><div class="ledger-details"><p>'+t('关税','Duty')+' · '+t(...G.taxes[x.rate].name)+'</p><dl>'+[[t('收入','Receipts'),n(x.revenue)],[t('维护与服务','Upkeep'),n(x.upkeep)],[t('建设','Works'),n(x.spend)],[t('年末国库','Treasury'),n(x.coins)],[t('居民','Residents'),n(x.pop)+'k'],[t('民心','Morale'),n(x.mood)],[t('商船','Ships'),x.ships],[t('粮食短缺','Food gap'),n(x.foodGap)+'k']].map(([k,v])=>'<div><dt>'+k+'</dt><dd>'+v+'</dd></div>').join('')+'</dl></div></details>';
 }).join('');
}
function renderEnding(){
 const done=s.status!=='active';$('#result').hidden=!done;$('#council').hidden=done;$('.capacities').hidden=done;$('#advance').disabled=done;$('#advance-five').disabled=done;
 if(!done)return;
 const a=G.legacy(s);
 const titles={complete:{voyage:t('航向远方的港湾','A harbor of voyages'),haven:t('灯火未熄的家园','A haven of lights'),industry:t('钢铁与潮水的城市','A city of steel and tides')},insolvent:t('财政枯竭，钟声止息','The treasury falls silent'),abandoned:t('无人守望的港湾','The deserted harbor')};
 $('#result-title').textContent=s.status==='complete'?titles.complete[a.profile]:titles[s.status];
 $('#result-text').textContent=(s.status==='complete'?t('九十九年的契约已经完成。','Your ninety-nine-year charter is complete.'):t('契约在第 ','The charter ended after ')+s.turn+t(' 年结束。',' years.'))+' '+t('每次建设、每场风暴与每个时代都留在这座城市。','Every building, storm and era remains recorded in your city.');
 $('#legacy-metrics').innerHTML=[[t('建设升级','Works completed'),a.built],[t('累计商船','Total arrivals'),a.ships],[t('人口峰值','Peak population'),n(a.peak)+'k'],[t('危机年份','Crisis years'),a.crises],[t('最终国库','Final treasury'),n(s.coins)]].map(([k,v])=>'<div><dt>'+k+'</dt><dd>'+v+'</dd></div>').join('');
}
function render(){
 $('#era').textContent=t(...G.eraNames[G.era(s.turn)]);$('#year').textContent=G.START+s.turn;
 $('#elapsed').textContent=t('已经营 ','Years elapsed: ')+s.turn+' / 99';
 [...$('#era-track').children].forEach((el,i)=>{el.classList.toggle('passed',i<G.era(s.turn));el.classList.toggle('active',i===G.era(s.turn))});
 $('#coins').textContent=n(s.coins);$('#people').textContent=n(s.pop);$('#mood').textContent=n(s.mood);$('#ships').textContent=s.log.length?s.log.at(-1).ships:'—';
 renderMap();renderDetail();forecast();renderLedger();renderEnding();
 $('#notice').textContent=notice;saveNow();
}
$('#plots').addEventListener('click',ev=>{const b=ev.target.closest('[data-site]');if(b)choose(b.dataset.site)});
$('#district-list').addEventListener('click',ev=>{const b=ev.target.closest('[data-site]');if(b)choose(b.dataset.site)});
$('#queue').addEventListener('click',ev=>{const b=ev.target.closest('[data-remove]');if(b){plan=plan.filter(i=>i!==b.dataset.remove);render()}});
function toggleBuild(){if(plan.includes(selected))plan=plan.filter(i=>i!==selected);else if(G.validatePlan(s,[...plan,selected]))plan.push(selected);render()}
$('#build').addEventListener('click',toggleBuild);$('#map-build').addEventListener('click',toggleBuild);
$('#rates').addEventListener('click',ev=>{const b=ev.target.closest('[data-rate]');if(b){rate=+b.dataset.rate;render()}});
function advance(count){
 const result=G.advance(s,plan,rate,count);if(!result)return;
 s=result.state;plan=[];
 notice=result.reason==='era'?t('新时代开启，新的地块已开放。','A new era opens additional sites.'):result.reason==='crisis'?t('航程暂停：请检视国库与民生。','Passage paused: review reserves and public services.'):'';
 if(s.turn>=3)stamp('harbor');render();
 if(s.status!=='active')$('#result').focus({preventScroll:true});
}
$('#advance').addEventListener('click',()=>advance(1));$('#advance-five').addEventListener('click',()=>advance(5));
$('#map-zoom').addEventListener('click',()=>{zoom=true;$('#map-world').classList.add('zoomed');$('#map-zoom').setAttribute('aria-pressed','true')});
$('#map-fit').addEventListener('click',()=>{zoom=false;$('#map-world').classList.remove('zoomed');$('#map-zoom').setAttribute('aria-pressed','false');$('#map-scroll').scrollLeft=0});
$('#reset').addEventListener('click',()=>$('#confirm').showModal());
$('#confirm').addEventListener('close',()=>{if($('#confirm').returnValue==='yes'){s=G.initial((Date.now()>>>0));plan=[];rate=1;selected='old-quay';notice='';render()}});
function download(){
 const a=G.legacy(s),header=['Year','Event','Works','Duty','Receipts (k crowns)','Upkeep','Construction','Treasury','Population (k)','Morale','Ships','Food gap'];
 const csv=[header.join(','),...s.log.map(x=>[x.year,x.event,x.plan.join('+'),x.rate,x.revenue,x.upkeep,x.spend,x.coins,x.pop,x.mood,x.ships,x.foodGap].join(','))].join('\r\n');
 const blob=new Blob(['\ufeff'+csv],{type:'text/csv;charset=utf-8'}),url=URL.createObjectURL(blob),link=document.createElement('a');
 link.href=url;link.download='fogharbor-'+s.seed+'-chronicle.csv';link.click();setTimeout(()=>URL.revokeObjectURL(url),3000);
}
$('#download').addEventListener('click',download);$('#export').addEventListener('click',download);
async function exportMap(){
 const button=$('#download-map');button.disabled=true;
 try{
  const response=await fetch($('#harbor-image').src);if(!response.ok)throw new Error('Map unavailable');
  const img=await response.blob();
  const encoded=await new Promise((resolve,reject)=>{const reader=new FileReader();reader.onload=()=>resolve(reader.result);reader.onerror=reject;reader.readAsDataURL(img)});
  const esc=v=>String(v).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&apos;'}[c]));
  const plots=G.sites.map(site=>{const x=site.x*16.72,y=site.y*9.41,l=s.levels[site.id];if(!l)return '';
    return '<g transform="translate('+x+' '+y+')"><circle r="24" fill="#152644" stroke="#f4d8a4" stroke-width="2"/><g transform="translate(-19 -19)">'+silhouette(site.type,l).replace('<svg viewBox="0 0 40 40" aria-hidden="true">','<svg width="40" height="40" viewBox="0 0 40 40">')+'</g><text y="37" text-anchor="middle" paint-order="stroke" stroke="#071126" stroke-width="4" fill="#fff2d2" font-size="15">'+esc(t(...site.name))+' · '+l+'</text></g>'
  }).join('');
  const xml='<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1672" height="1020" viewBox="0 0 1672 1020"><style>.building{stroke:#e6d6b6;stroke-width:1.2;fill:#43516b;stroke-linejoin:round}.lit{fill:#fbe0a7}text{font-family:Georgia,sans-serif}</style><image href="'+encoded+'" width="1672" height="941"/>'+plots+'<rect y="941" width="1672" height="79" fill="#08162e"/><text x="28" y="976" fill="#f4d7a6" font-size="27">'+esc(t('雾港纪事 · 我的港城','Fogharbor · My city'))+' · '+(G.START+s.turn)+'</text><text x="28" y="1003" fill="#dbe5f4" font-size="16">'+esc(t('居民（千人）','Residents (k)'))+' '+n(s.pop)+' · '+esc(t('国库（千克朗）','Treasury (k crowns)'))+' '+n(s.coins)+' · '+esc(t('民心','Morale'))+' '+n(s.mood)+'</text></svg>';
  const url=URL.createObjectURL(new Blob([xml],{type:'image/svg+xml;charset=utf-8'})),a=document.createElement('a');a.href=url;a.download='fogharbor-'+s.seed+'-city.svg';a.click();setTimeout(()=>URL.revokeObjectURL(url),3000);
 }catch{LY.notify(t('地图保存失败，请重试。','Could not save the map. Please try again.'))}
 finally{button.disabled=false}
}
$('#download-map').addEventListener('click',exportMap);

const motion=$('#motion-control'),reduced=matchMedia('(prefers-reduced-motion: reduce)');
let paused=reduced.matches;
function applyMotion(){
 document.body.dataset.motion=paused?'paused':'playing';
 motion.setAttribute('aria-pressed',String(paused));motion.setAttribute('aria-label',paused?t('恢复海雾动画','Resume harbor animation'):t('暂停海雾动画','Pause harbor animation'));
 motion.innerHTML=paused?'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 4v16l12-8Z"/></svg>':'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5v14M15 5v14"/></svg>';
 const svg=$('.ship-lanes');if(paused)svg.pauseAnimations();else svg.unpauseAnimations();
}
motion.addEventListener('click',()=>{paused=!paused;applyMotion()});reduced.addEventListener('change',e=>{paused=e.matches;applyMotion()});
document.documentElement.classList.add('enhanced');
function closeMenu(){$('#masthead').classList.remove('nav-open');$('#menu-toggle').setAttribute('aria-expanded','false');$('#menu-toggle path').setAttribute('d','M2.5 6h19m-19 6h19m-19 6h19')}
$('#menu-toggle').addEventListener('click',()=>{const open=$('#masthead').classList.toggle('nav-open');$('#menu-toggle').setAttribute('aria-expanded',String(open));$('#menu-toggle path').setAttribute('d',open?'m5 5 14 14M5 19 19 5':'M2.5 6h19m-19 6h19m-19 6h19')});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&$('#masthead').classList.contains('nav-open')){closeMenu();$('#menu-toggle').focus({preventScroll:true})}});
$('#navigation').addEventListener('click',closeMenu);
document.addEventListener('lylanguage',()=>{render();applyMotion()});
applyMotion();render();
})();
