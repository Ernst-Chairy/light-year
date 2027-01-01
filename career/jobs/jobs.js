(() => {
'use strict';
const list=document.getElementById('job-list');
if(!list)return;
const cards=Array.from(list.querySelectorAll('.job-card')), byId=new Map(cards.map(c=>[c.id,c]));
const search=document.getElementById('job-search'),cat=document.getElementById('job-cat'),state=document.getElementById('job-state'),order=document.getElementById('job-order');
const count=document.getElementById('job-count'),empty=document.getElementById('job-empty');
const labels={open:['见投递入口','Apply shown'],verify:['开放待核','Availability unconfirmed'],closed:['已结束／归档','Ended / archived']};
const stages={saved:['待研究','Researching'],ready:['准备投递','Preparing'],applied:['已投递','Applied'],interview:['面试中','Interviewing'],offer:['已获邀约','Offer'],archived:['个人归档','Archived']};
const stageOrder=Object.keys(stages), KEY='light-year.career.radar.local.v1', MAX_NOTE=500, MAX_FILE=256*1024;
const t=(zh,en)=>document.documentElement.lang==='en'?en:zh;
const tr=pair=>t(...pair);
const element=(tag,cls='',txt='')=>{const el=document.createElement(tag);if(cls)el.className=cls;if(txt)el.textContent=txt;return el};
const button=(txt,fn,cls='radar-desk-button')=>{const el=element('button',cls,txt);el.type='button';el.addEventListener('click',fn);return el};
const sourceLink=(anchor,txt)=>{const el=element('a','radar-desk-link',txt);el.setAttribute("href",anchor.getAttribute("href"));return el};
function today(){const parts=new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Shanghai',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(new Date());const val=x=>parts.find(p=>p.type===x).value;return val('year')+'-'+val('month')+'-'+val('day')}
function effective(card){return card.dataset.state==='closed'||(card.dataset.deadline&&card.dataset.deadline<today())?'closed':card.dataset.state}
function daysUntil(card){return card.dataset.deadline?(Date.parse(card.dataset.deadline+'T00:00:00Z')-Date.parse(today()+'T00:00:00Z'))/86400000:null}
function blank(){return {version:1,entries:Object.create(null),compare:[]}}
function validate(obj){
 if(!obj||obj.version!==1||!obj.entries||Array.isArray(obj.entries)||typeof obj.entries!=='object'||!Array.isArray(obj.compare)||obj.compare.length>4)throw Error('schema');
 const result=blank(), keys=Object.keys(obj.entries);if(keys.length>500||new Set(obj.compare).size!==obj.compare.length)throw Error('limit');
 // Only known public identifiers can be imported. Never use imported names, URLs or markup.
 for(const id of keys){const item=obj.entries[id];if(!item||!stageOrder.includes(item.stage)||typeof item.note!=='string'||item.note.length>MAX_NOTE)throw Error('entry');if(byId.has(id))result.entries[id]={stage:item.stage,note:item.note}}
 for(const id of obj.compare){if(typeof id!=='string')throw Error('compare');if(byId.has(id))result.compare.push(id)}
 return result
}
let data=blank(),persistent=true,badStored=false;
try{const raw=localStorage.getItem(KEY);if(raw!==null){try{data=validate(JSON.parse(raw))}catch{badStored=true;}}}catch{persistent=false;}
function save(){try{localStorage.setItem(KEY,JSON.stringify(data));persistent=true;badStored=false;}catch{persistent=false;}refreshPrivacy()}
const ui=element('section','radar-desk');
ui.id='radar-desk';ui.setAttribute('aria-labelledby','radar-desk-title');
const deskTop=element('div','radar-desk-top'),title=element('h2');title.id='radar-desk-title';
const summary=element('p','radar-desk-summary'),actions=element('div','radar-desk-actions');
const deskToggle=button('',()=>showPanel('saved'));deskToggle.id='show-saved';deskToggle.setAttribute('aria-controls','radar-desk-body');
const compareToggle=button('',()=>showPanel('compare'));compareToggle.id='show-compare';compareToggle.setAttribute('aria-controls','radar-desk-body');
actions.append(deskToggle,compareToggle);deskTop.append(title,summary,actions);ui.append(deskTop);
const privacy=element('p','radar-desk-privacy');ui.append(privacy);
const body=element('div','radar-desk-body');body.id='radar-desk-body';body.hidden=true;ui.append(body);
const feedback=element('p','radar-desk-feedback');feedback.setAttribute('role','status');feedback.setAttribute('aria-live','polite');ui.append(feedback);
const extra=element('div','radar-extra-filters');
function field(id){const label=element('label'),span=element('span'),select=element('select');select.id=id;label.append(span,select);extra.append(label);return {label,span,select}}
const due=field('job-deadline-window'),local=field('job-personal');
const assignment=document.getElementById('job-assignment');
document.querySelector(".radar-controls").before(ui);count.before(extra);
let panelMode='',message=null;
function tell(pair=null){message=pair;feedback.textContent=pair?tr(pair):''}
function refreshPrivacy(){
 privacy.textContent=!persistent?t('浏览器存储不可用：本次会话仍可使用，离开前请导出备份。','Browser storage is unavailable. This session still works; export a backup before leaving.'):badStored?t('发现无法读取的本机记录，本次未恢复；新修改将替换该记录。','Unreadable local records were not restored; a new change will replace that record.'):t('私人进度仅保存在此浏览器，不同步、不发送到网站或雇主。共享设备可见；请勿录入简历、联系方式等敏感信息。','Personal progress stays in this browser; it is not synced or sent to this site or employers. Visible on shared devices. Do not enter résumés, contact details or other sensitive information.');
}
function options(select,items){
 const old=select.value;select.replaceChildren(...items.map(([v,pair])=>{const el=element('option','',tr(pair));el.value=v;return el}));
 if(items.some(([v])=>v===old))select.value=old;
}
function updateButtonLabels(){
 title.textContent=t('我的岗位工作区','My job workspace');
 const n=Object.keys(data.entries).length;
 summary.textContent=t('收藏 '+n+' · 对比 '+data.compare.length+'/4','Saved '+n+' · Compare '+data.compare.length+'/4');
 deskToggle.textContent=t('★ 收藏与进度','★ Saved & progress');compareToggle.textContent=t('⇄ 岗位对比','⇄ Compare roles');
 deskToggle.setAttribute('aria-expanded',String(panelMode==='saved'));compareToggle.setAttribute('aria-expanded',String(panelMode==='compare'));
 due.span.textContent=t('截止窗口','Deadline window');local.span.textContent=t('本机进度','Personal progress');
 options(due.select,[['all',['不限','Any']],['7',['未来7天','Next 7 days']],['30',['未来30天','Next 30 days']],['known',['有明确截止','Known deadline']],['unknown',['未公布','Not announced']],['past',['已过日期','Deadline passed']]]);
 options(local.select,[['all',['全部','All']],['tracked',['仅收藏','Saved only']],['untracked',['未收藏','Not saved']],...Object.entries(stages)]);
 refreshPrivacy();feedback.textContent=message?tr(message):'';
 for(const card of cards){const saved=!!data.entries[card.id],chosen=data.compare.includes(card.id),a=card.querySelector('.save-job'),b=card.querySelector('.compare-job');
  a.textContent=saved?t('★ 已收藏','★ Saved'):t('☆ 收藏','☆ Save');a.setAttribute('aria-pressed',String(saved));
  b.textContent=chosen?t('✓ 已选对比','✓ Selected'):t('＋ 对比','＋ Compare');b.setAttribute('aria-pressed',String(chosen));
  const view=card.querySelector('.view-job-compare');view.textContent=t('查看对比','View comparison');view.hidden=!chosen;card.querySelector('.radar-card-feedback').textContent='';
  const stage=card.querySelector('.local-job-stage');stage.textContent=saved?t('个人：','Personal: ')+tr(stages[data.entries[card.id].stage]):'';
 }
}
function refresh(){updateButtonLabels();update();if(panelMode)renderPanel()}
function removeSaved(id,focus=true){delete data.entries[id];save();tell(['已从本机收藏移除。','Removed from local saved list.']);refresh();if(focus)deskToggle.focus()}
function scrollDesk(){const top=ui.getBoundingClientRect().top+window.scrollY-(document.querySelector('#career-poetic-mast')?.getBoundingClientRect().height||0)-12;window.scrollTo({top:Math.max(0,top),behavior:'instant'})}
function toggleSaved(id,focus){if(data.entries[id]){showPanel('saved',true);scrollDesk();deskToggle.focus({preventScroll:true});return}data.entries[id]={stage:'saved',note:''};save();tell(['已收藏。可在工作区编辑个人进度。','Saved. Edit your personal progress in the workspace.']);refresh();focus?.focus()}
function toggleCompare(id){const i=data.compare.indexOf(id);if(i>=0)data.compare.splice(i,1);else if(data.compare.length===4){tell(['最多比较4个岗位，请先移除一个。','Compare up to four roles. Remove one first.']);byId.get(id).querySelector('.radar-card-feedback').textContent=t('已选满4个','Four selected');return}else data.compare.push(id);save();tell(null);refresh()}
function showPanel(mode,force=false){panelMode=panelMode===mode&&!force?'':mode;body.hidden=!panelMode;updateButtonLabels();if(panelMode)renderPanel();else body.replaceChildren()}
const panelHeading=arr=>element('h3','',tr(arr));
const cardName=c=>c.querySelector('.company').textContent+' · '+c.querySelector('h2').textContent;
function deskHeader(heading,sub){const row=element('div','desk-panel-heading');const close=button(t('收起','Collapse'),()=>{const old=panelMode;showPanel(old);(old==='saved'?deskToggle:compareToggle).focus()});row.append(panelHeading(heading),close);body.append(row,element('p','desk-panel-caption',tr(sub)))}
function renderSaved(){
 deskHeader(['收藏与投递进度','Saved jobs & application progress'],['以下为个人手动记录，不改变公开招聘状态。','These are your manual records; they do not change employer availability.']);
 const entries=Object.entries(data.entries).sort(([a,x],[b,y])=>stageOrder.indexOf(x.stage)-stageOrder.indexOf(y.stage)||a.localeCompare(b));
 if(!entries.length)body.append(element('p','desk-panel-empty',t('还没有收藏。点击岗位下的「收藏」即可开始。','No saved jobs yet. Select Save under any listing to begin.')));
 const board=element('div','desk-saved-list');
 for(const [id,item] of entries){const card=byId.get(id),row=element('article','desk-saved-row');row.dataset.job=id;
  const info=element('div','desk-saved-info'),h=element('h4','',cardName(card));info.append(h,element('p','desk-availability',tr(labels[effective(card)])),element('p','desk-assignment',card.querySelector('.assignment-badge').textContent),element('p','desk-loc',card.querySelector('.job-meta>span').textContent));
  const links=element('div','desk-saved-links');links.append(sourceLink(card.querySelector('.job-actions .primary'),t('官网入口 ↗','Employer ↗')),button(t('查看公开详情','Show public record'),()=>{search.value=card.querySelector('h2').textContent;cat.value='all';state.value='all';due.select.value='all';local.select.value='all';assignment.value='all';update();card.scrollIntoView({block:'start',behavior:'auto'});card.querySelector('.save-job').focus({preventScroll:true})}));info.append(links);
  const controls=element('div','desk-saved-fields'),stageLabel=element('label','',t('个人阶段','Your stage')),select=element('select');select.className='desk-stage';stageLabel.append(select);options(select,Object.entries(stages));select.value=item.stage;select.addEventListener('change',()=>{item.stage=select.value;save();refresh();body.querySelector('.desk-saved-row[data-job="'+id+'"] .desk-stage')?.focus()});
  const noteLabel=element('label','',t('简短备注（最多500字）','Brief note (up to 500 characters)')),note=element('textarea');note.className='desk-note';note.rows=2;note.maxLength=MAX_NOTE;note.value=item.note;note.placeholder=t('例如：核实驻外周期','e.g. Confirm overseas rotation');noteLabel.append(note);note.addEventListener('input',()=>{item.note=note.value.slice(0,MAX_NOTE);save()});
  const remove=button(t('移除收藏','Remove from saved'),()=>{if(confirm(t('移除此收藏及其本机阶段和备注？','Remove this saved job and its local stage and note?')))removeSaved(id)});controls.append(stageLabel,noteLabel,remove);row.append(info,controls);board.append(row)
 }
 body.append(board);
 const backup=element('div','desk-backup'),file=element('input');file.type='file';file.id='desk-backup-file';file.accept='.json,application/json';file.setAttribute('aria-label',t('导入本机备份','Import local backup'));
 file.addEventListener('change',async()=>{const f=file.files[0];if(!f)return;try{if(f.size>MAX_FILE)throw Error('size');const incoming=validate(JSON.parse(await f.text()));let added=0;
  for(const [id,item] of Object.entries(incoming.entries))if(!data.entries[id]){data.entries[id]=item;added++}
  for(const id of incoming.compare)if(!data.compare.includes(id)&&data.compare.length<4)data.compare.push(id);
  save();tell([added+' 条新收藏已合并。现有备注保留；对比至多4个。',added+' new saved jobs merged. Existing notes kept; comparisons capped at four.']);refresh();deskToggle.focus();
 }catch{tell(['无效备份或文件过大；现有记录未修改。','Invalid backup or oversized file; existing records were not changed.']);file.value=''}});
 const exportBtn=button(t('下载 JSON 备份','Download JSON backup'),()=>{const blob=new Blob([JSON.stringify(data,null,2)],{type:'application/json'}),url=URL.createObjectURL(blob),a=element('a');a.href=url;a.download='career-radar-local-backup.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);tell(['备份包含私人备注，请妥善保存。','Your backup contains private notes. Store it carefully.'])});exportBtn.id='desk-export';
 const importBtn=button(t('合并本机备份','Merge local backup'),()=>file.click());importBtn.id='desk-import';file.hidden=true;
 backup.append(exportBtn,importBtn,file,element('small','',t('备份只在本机打开；合并不会覆盖已收藏记录。','Backup opens locally. Merge preserves existing saved records.')));body.append(backup)
}
function renderCompare(){
 deskHeader(['岗位对比','Compare vacancies'],['选择至多4条公开岗位，逐项比较真实来源的要求；薪资没有结构化来源，不作估算。','Select up to four public listings and compare sourced requirements. Pay is not structured in the verified dataset, so no estimates are supplied.']);
 const selected=data.compare.map(id=>byId.get(id)).filter(Boolean);
 if(!selected.length){body.append(element('p','desk-panel-empty',t('点击岗位上的「对比」添加候选。','Select Compare under any listing to add candidates.')));return}
 const wrapper=element('div','desk-compare-scroll');wrapper.tabIndex=0;wrapper.setAttribute('role','region');wrapper.setAttribute('aria-label',t('可横向滚动的岗位对比表','Horizontally scrollable job comparison'));
 const table=element('table','desk-compare-table');table.style.setProperty('--columns',selected.length);const thead=table.createTHead(),head=thead.insertRow(),field=element('th','',t('比较项目','Criteria'));field.scope='col';head.append(field);
 for(const card of selected){const th=element('th');th.scope='col';th.append(element('p','',cardName(card)),button(t('移除','Remove'),()=>{toggleCompare(card.id);compareToggle.focus()}));head.append(th)}
 const tbody=table.createTBody();
 const rows=[
 [['类别／海外类型','Pathway / overseas type'],c=>c.querySelector('.chip').textContent],
 [['派驻方式','Assignment pathway'],c=>c.querySelector('.assignment-badge').textContent],
 [['工作地点／派驻','Location / assignment'],c=>c.querySelector('.job-meta>span').textContent],
 [['公开招聘状态','Employer availability'],c=>tr(labels[effective(c)])],
 [['学历／毕业','Degree / cohort'],c=>c.querySelectorAll('dl dd')[0].textContent],
 [['工作内容','Work'],c=>c.querySelectorAll('dl dd')[1].textContent],
 [['岗位要求／语言','Requirements / language'],c=>c.querySelectorAll('dl dd')[2].textContent],
 [['截止','Deadline'],c=>c.querySelectorAll('dl dd')[3].textContent],
 [['需进一步核实','Caveats'],c=>c.querySelector('.caveat>span:last-child').textContent],
 [['官方及证据来源','Employer & evidence'],c=>{const links=element('div','desk-source-links');links.append(sourceLink(c.querySelector('.job-actions .primary'),t('雇主入口 ↗','Employer ↗')),sourceLink(c.querySelector('.job-actions .step-link'),t('证据／批次 ↗','Evidence ↗')),element('small','',c.querySelector('.job-meta>span:last-child').textContent));return links}],
 ];
 for(const [pair,read] of rows){const row=tbody.insertRow(),th=element('th','',tr(pair));th.scope='row';row.append(th);for(const card of selected){const td=row.insertCell(),value=read(card);if(typeof value==='string')td.textContent=value;else td.append(value)}}
 wrapper.append(table);body.append(element('p','desk-scroll-hint',t('手机可横向滑动，首列保持可见。','Swipe or scroll horizontally; the criteria column stays visible.')),wrapper)
}
function renderPanel(){body.replaceChildren();if(panelMode==='saved')renderSaved();else if(panelMode==='compare')renderCompare()}
for(const card of cards){const strip=element('div','radar-card-tools'),saveBtn=button('',()=>toggleSaved(card.id,saveBtn),'radar-desk-button save-job'),compareBtn=button('',()=>toggleCompare(card.id),'radar-desk-button compare-job'),stage=element('span','local-job-stage'),view=button('',()=>{showPanel('compare',true);scrollDesk();compareToggle.focus({preventScroll:true})},'radar-desk-button view-job-compare'),msg=element('span','radar-card-feedback');msg.setAttribute('role','status');strip.append(saveBtn,compareBtn,view,stage,msg);card.append(strip)}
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
   const assignmentMatch=assignment.value==='all'||(assignment.value==='target'?['long-term','overseas-role','training-conditional'].includes(card.dataset.assignment):card.dataset.assignment===assignment.value);
   const days=daysUntil(card),d=due.select.value,deadlineMatch=d==='all'||(d==='known'&&days!==null)||(d==='unknown'&&days===null)||(d==='past'&&days!==null&&days<0)||(['7','30'].includes(d)&&days!==null&&days>=0&&days<=Number(d)&&status!=='closed');
   const personal=local.select.value,item=data.entries[card.id],personalMatch=personal==='all'||(personal==='tracked'&&!!item)||(personal==='untracked'&&!item)||(item?.stage===personal);
   card.hidden=!(statusMatch&&categoryMatch&&searchMatch&&deadlineMatch&&personalMatch&&assignmentMatch);
   if(!card.hidden)visible++;
   list.append(card);
 }
 count.textContent=en?visible+' of '+cards.length+' leads':visible+' / '+cards.length+' 条线索';
 empty.hidden=visible!==0;
}
for(const el of [search,cat,state,order,due.select,local.select,assignment])el.addEventListener(el===search?'input':'change',update);
document.getElementById('reset-jobs').addEventListener('click',()=>{search.value='';cat.value='all';state.value='current';order.value='deadline';due.select.value='all';local.select.value='all';assignment.value='all';update();search.focus()});
new MutationObserver(refresh).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
window.addEventListener('storage',e=>{if(e.key===KEY){try{data=e.newValue===null?blank():validate(JSON.parse(e.newValue));refresh()}catch{tell(['本机其他窗口中的数据无法读取。','Could not read records from another tab.'])}}});
refresh();
})();
