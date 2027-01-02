const OVERLAY=window.MATCHDAY_OVERLAY.matches;
const D=window.MATCHDAY_DATA, M=D.matches, byId=new Map(M.map(m=>[m.id,m])), $=id=>document.getElementById(id);
const dict={season:['Season','赛季'],calendar:['Calendar','赛历'],archive:['Archive','档案'],sources:['Sources','来源'],eyebrow:['Scene IV · Football after dark','第四幕 · 球场夜色'],title:['Matchday','球场之夜'],intro:['Two clubs. One city. Every match leaves a trace beneath the floodlights.','两支球队，同一座城市。每场比赛，都是灯火之下的一段旅程。'],jump:['Walk the season ↓','沿赛季漫步 ↓'],seasonTitle:['A city, two journeys','一座城市，两条航迹'],seasonIntro:['Follow Manchester City and Manchester United from the first fixture to the last published date. Each light marks a match.','从首场比赛到最后一个已公布赛程，沿曼城、曼联两条轨迹而行。每一点灯光，都代表一场比赛。'],competition:['Competition','赛事'],club:['Club','球队'],win:['● Win','● 胜'],draw:['● Draw','● 平'],loss:['● Loss','● 负'],future:['○ Upcoming / unconfirmed','○ 待赛／未确认'],city:['Manchester City','曼彻斯特城'],united:['Manchester United','曼彻斯特联'],calendarTitle:['Under the lights','灯火之下的赛历'],calendarIntro:['Choose a date in the season calendar. All Premier League and published Champions League fixtures are included, alongside the two Manchester clubs’ known cups.','选择赛历日期：完整英超、已公布欧冠，以及曼彻斯特两队已确定的杯赛。'],archiveTitle:['Find a match','检索比赛'],archiveIntro:['Search the opponents or select a competition and club to revisit a result, or inspect a scheduled match.','搜索对手，或按赛事和球队检索历史比分及未来赛程。'],search:['Search','搜索'],matchTitle:['Inside the match','比赛之内'],matchIntro:['A match is more than a score. The file uses only information present in the cited sources.','比分之外的比赛档案，仅展示来源确实公布的数据。'],sourceTitle:['The record behind the lights','灯火背后的档案'],sourceIntro:['A periodically refreshed, sourced snapshot, not a live score feed. Future kickoff times and cup opponents may change. Null values are unknown, never zero.','定期从可追溯来源更新的数据快照，非实时比分。未来开球时间与杯赛对手可能调整；缺失值表示未知，绝非零。'],coverage:['Coverage: Premier League regular season, Champions League qualification and league phase, and published Manchester City / United fixtures in domestic cups and friendlies. Later cup rounds appear only when known. No unreleased starting XIs or estimated statistics are displayed. Times in UTC unless specified, calendar dates follow the source fixture date.','覆盖英超常规赛、欧冠资格赛与联赛阶段，以及曼城、曼联已公布的国内杯赛和友谊赛。后续杯赛以实际公布为准。未发布阵容及估计统计量不予展示。时间默认 UTC，日期遵循原始赛程。'],footer:['Light-year · Explore / Matchday · Private interactive prototype','光年之境 · 互动探索 / 球场之夜 · 私人交互原型']};
Object.assign(dict,{evidence:['Evidence','详细资料'],matchdayLabel:['TWO GROUNDS · 2026–27','双城灯火 · 2026–27'],modernTitle:['Matchday','球场之夜'],modernIntro:['A season in Manchester. Every fixture, every result, one clear record.','曼彻斯特的一整个赛季。每场比赛，每份结果，都有真实可循的记录。'],openCalendar:['Open the calendar','打开赛历'],nearbyLabel:['THE NEXT FIXTURES','近期赛程'],nearbyTitle:['Around matchday','比赛前后'],fullCalendar:['Full calendar →','完整赛历 →'],recentMatches:['Latest results','最近赛果'],upcomingMatches:['Upcoming fixtures','即将开赛'],seasonLabel:['2026–27 · CLUB JOURNEYS','2026–27 · 双队赛季'],overviewTitle:['Two clubs, one season','双队赛季'],fullSeason:['Season journey →','赛季航迹 →']});
const localDay=(()=>{const d=new Date();return [d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-')})();
let zh=document.documentElement.lang.startsWith("zh"), day=localDay<'2026-07-01'?'2026-07-01':localDay>'2027-06-30'?(M.at(-1)?.date||'2027-06-30'):localDay, month=day.slice(0,7), selected=M.findLast(m=>m.status==='finished'&&m.score?.ft&&m.focus?.includes('manchester-city')&&Object.values(OVERLAY[m.id]?.statistics||{}).some(v=>Array.isArray(v)&&v.some(n=>typeof n==='number'&&Number.isFinite(n))))?.id||M.findLast(m=>m.status==='finished'&&m.focus?.includes('manchester-city'))?.id||M[0].id;const tr=(en,cn)=>zh?cn:en;
const names=Object.fromEntries(D.clubs.map(c=>[c.name,window.MATCHDAY_CLUB_NAMES_ZH[c.id]||c.name]));
let route=document.body.dataset.page, root=document.body.dataset.root;let query=new URLSearchParams(location.search), saved=query.get('match');if(saved&&byId.has(saved))selected=saved;function archiveURL(id){return root+(zh?'zh/':'')+'archive/?match='+encodeURIComponent(id)+'#match'}
function esc(s){return String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}function team(s){return esc(zh?(names[s]||s):s)}
const clubById=new Map(D.clubs.map(c=>[c.id,c]));
function badge(id,kind='small'){
 const c=clubById.get(id),raw=c?.name||id||'',words=raw.replace(/[^A-Za-z0-9 ]/g,'').split(/\s+/).filter(Boolean),letters=id==='manchester-city'?'MCI':id==='manchester-united'?'MUN':words.length>1?words.slice(0,3).map(w=>w[0]).join('').toUpperCase():raw.slice(0,3).toUpperCase();
 const map=window.MATCHDAY_CRESTS||D.crests||window.MATCHDAY_OVERLAY?.crests||{},entry=map[id],value=typeof entry==='string'?entry:entry?.image_url||entry?.image||entry?.url||entry?.src;
 let src='';try{const u=new URL(value);if(u.protocol==='https:'&&(u.hostname==='football-logos.cc'||u.hostname.endsWith('.football-logos.cc')))src=u.href}catch{}
 return '<span class="club-badge '+esc(kind)+clubAccent(id)+'" aria-hidden="true"><span class="badge-fallback">'+esc(letters||'•')+'</span>'+(src?'<img data-crest src="'+esc(src)+'" alt="" loading="lazy" decoding="async" referrerpolicy="no-referrer">':'')+'</span>';
}
document.addEventListener('load',e=>{if(e.target.matches?.('img[data-crest]'))e.target.closest('.club-badge').dataset.loaded='true'},true);
document.addEventListener('error',e=>{if(e.target.matches?.('img[data-crest]')){e.target.hidden=true;e.target.closest('.club-badge').dataset.failed='true'}},true);
const competitions={'all':['All competitions','全部赛事'],'premier-league':['Premier League','英超'],'champions-league':['Champions League','欧冠'],'cups':['All cups','全部杯赛'],'efl-cup':['EFL Cup','联赛杯'],'fa-cup':['FA Cup','足总杯'],'community-shield':['Community Shield','社区盾'],'friendly':['Friendly','友谊赛']};function cp(s){let a=competitions[s];return a?tr(...a):esc(s)}function matchComp(m,f){return f==='all'||m.competition===f||(f==='cups'&&['champions-league','efl-cup','fa-cup','community-shield'].includes(m.competition))}function matchClub(m,f){return f==='all'||m.home_id===f||m.away_id===f||(f==='focus'&&m.focus?.length)}function score(m){return m.score?.ft?.join(' – ')||'—'}function status(m){return m.status==='finished'?tr('Finished','已完赛'):m.status==='scheduled'?tr('Scheduled','已排定'):m.status==='postponed'?tr('Postponed','已延期'):tr('Unconfirmed','待确认')}function round(m){let r=m.round||'';if(!zh)return esc(r);return esc(r.replace(/Matchday (\d+)/,'第 $1 轮').replace('First qualifying round','资格赛首轮').replace('Second qualifying round','资格赛第二轮').replace('Third qualifying round','资格赛第三轮').replace('League phase','联赛阶段').replace('Play-off round','附加赛'))}function options(id,vals,labels){if(!$(id))return;let old=$(id).value;$(id).innerHTML=vals.map(v=>'<option value="'+esc(v)+'">'+labels(v)+'</option>').join('');if(vals.includes(old))$(id).value=old}function controls(){['railFilter','calendarFilter','archiveFilter'].forEach(id=>options(id,Object.keys(competitions),cp));['calendarClub','archiveClub'].forEach(id=>options(id,['all','focus','manchester-city','manchester-united'],v=>({'all':tr('All clubs','全部球队'),'focus':tr('Manchester clubs','曼城＋曼联'),'manchester-city':tr('Man City','曼城'),'manchester-united':tr('Man United','曼联')}[v])));if($('archiveEvidence'))options('archiveEvidence',evidenceOptions(),evidenceLabel);if($('search'))$('search').placeholder=tr('Team name','球队名称')}
function monthName(s){return new Date(s+'-01T00:00:00Z').toLocaleDateString(zh?'zh-CN':'en-GB',{month:'long',year:'numeric',timeZone:'UTC'})}function result(m,id){if(m.status!=='finished'||!m.score?.ft)return 'future';let home=m.home_id===id,[a,b]=m.score.ft;return a===b?'D':(home?a>b:b>a)?'W':'L'}
function rail(id,out,rec){if(!$(out))return;let rows=M.filter(m=>matchClub(m,id)&&matchComp(m,($('railFilter')||$('teamFilter')).value));let counts={W:0,D:0,L:0,future:0};let prev='',parts=[];rows.forEach(m=>{let r=result(m,id);counts[r]++;let mo=m.date.slice(0,7);if(mo!==prev){parts.push('<div class="monthlabel">'+monthName(mo)+'</div>');prev=mo}let opp=m.home_id===id?m.away:m.home,oppId=m.home_id===id?m.away_id:m.home_id;parts.push('<button class="node '+r+'" data-match="'+esc(m.id)+'"><span>'+esc(m.date.slice(5))+'</span><span class="opponent-club">'+badge(oppId)+'<span>'+team(opp)+'<small class="tiny">'+cp(m.competition)+(m.score?.penalties?' · '+tr('PSO','点球')+' '+m.score.penalties.join('–'):'')+' · '+(m.neutral?tr('Neutral','中立场'):m.home_id===id?tr('Home','主场'):tr('Away','客场'))+'</small></span></span><strong>'+score(m)+(r!=='future'?'<small class="tiny">'+r+'</small>':'')+'</strong></button>')});$(out).innerHTML=parts.join('')||tr('No fixtures','无赛程');$(rec).textContent=zh?`${counts.W}胜 · ${counts.D}平 · ${counts.L}负 · ${counts.future}待赛`:`${counts.W}W · ${counts.D}D · ${counts.L}L · ${counts.future} to play` }
function row(m,showEvidence=false){let badges=showEvidence===true?['lineup','formation','statistics','events'].filter(f=>hasEvidence(m,f)).map(f=>'<span class="evidence-tag">'+({lineup:tr('XI','首发'),formation:tr('Formation','阵型'),statistics:tr('Stats','统计'),events:tr('Events','事件')}[f])+'</span>').join(''):'';return '<button class="matchrow" data-match="'+esc(m.id)+'"><span class="comp">'+esc(m.date.slice(5))+'<br>'+cp(m.competition)+(badges?'<span class="evidence-tags">'+badges+'</span>':'')+'</span><span class="home match-club">'+badge(m.home_id)+'<span>'+team(m.home)+'</span></span><strong class="score">'+score(m)+'</strong><span class="away match-club"><span>'+team(m.away)+'</span>'+badge(m.away_id)+'</span><span aria-hidden="true">›</span></button>'}
function programmeRow(m){const utc=m.kickoff_utc?m.kickoff_utc.slice(11,16)+' UTC':tr('TBC','待公布');return '<button class="matchrow programme-row" data-match="'+esc(m.id)+'"><span class="comp">'+esc(utc)+'<br>'+cp(m.competition)+'<br><small class="tiny">'+status(m)+'</small></span><span class="home match-club">'+badge(m.home_id)+'<span>'+team(m.home)+'</span></span><strong class="score">'+score(m)+'</strong><span class="away match-club"><span>'+team(m.away)+'</span>'+badge(m.away_id)+'</span><span aria-hidden="true">›</span></button>'}
function renderCalendar(){if(!$("calendarGrid"))return;let rows=M.filter(m=>matchComp(m,$('calendarFilter').value)&&matchClub(m,$('calendarClub').value)), dates={};rows.forEach(m=>(dates[m.date]??=[]).push(m));$('month').textContent=monthName(month);let start=new Date(month+'-01T00:00:00Z'),offset=(start.getUTCDay()+6)%7,days=new Date(Date.UTC(start.getUTCFullYear(),start.getUTCMonth()+1,0)).getUTCDate();let parts=(zh?['一','二','三','四','五','六','日']:['Mon','Tue','Wed','Thu','Fri','Sat','Sun']).map(d=>'<div class="weekday">'+d+'</div>');for(let i=0;i<offset;i++)parts.push('<div class="day empty"></div>');for(let n=1;n<=days;n++){let dt=month+'-'+String(n).padStart(2,'0'),items=dates[dt]||[], dots=items.slice(0,6).map(m=>'<i class="dot '+(m.focus?.includes('manchester-city')?'city':m.focus?.includes('manchester-united')?'united':'')+'"></i>').join('');parts.push('<button class="day" data-day="'+dt+'" aria-current="'+(day===dt)+'" aria-label="'+dt+' '+items.length+'"><span class="daynum">'+n+'</span><span class="dots">'+dots+'</span>'+(items.length?'<span class="daycount">'+items.length+' '+tr('matches','场')+'</span>':'')+'</button>')}while((parts.length-7)%7)parts.push('<div class="day empty"></div>');$('calendarGrid').innerHTML=parts.join('');let found=dates[day]||[];$('calendarResults').innerHTML='<p class="eyebrow">'+tr('MATCHDAY PROGRAMME','当天节目单')+'</p><h3>'+esc(day)+'</h3><p class="no-data">'+tr('Fixture date in the source venue/competition time zone; kickoff shown in UTC. Your local calendar date may differ.','日期按来源比赛地或赛事时区；开球时间显示 UTC。北京时间可能跨日。')+'</p>'+(found.map(programmeRow).join('')||'<p class="no-data">'+tr('No published fixtures for this selection.','这一筛选下暂无已公布比赛。')+'</p>')}
function archiveQuery(){const q=new URLSearchParams(location.search);for(const [key,id] of [['competition','archiveFilter'],['club','archiveClub'],['evidence','archiveEvidence']]){let value=$(id).value;if(value==='all')q.delete(key);else q.set(key,value)}history.replaceState(null,'','?'+q.toString()+location.hash)}
function renderArchive(){if(!$('archiveResults'))return;const q=$('search').value.trim().toLowerCase(),club=$('archiveClub').value,kind=$('archiveEvidence').value||'all';let rows=M.filter(m=>matchComp(m,$('archiveFilter').value)&&matchClub(m,club)&&hasEvidence(m,kind,club)&&(!q||[m.home,m.away,names[m.home],names[m.away]].filter(Boolean).some(v=>v.toLowerCase().includes(q))));rows.sort((a,b)=>{const x=complete(a),y=complete(b);return x!==y?(x?-1:1):(x?-1:1)*a.date.localeCompare(b.date)||a.id.localeCompare(b.id)});$('archiveNote').textContent=rows.length+' '+tr('published fixtures','场已公布赛程')+' · '+rows.filter(m=>hasEvidence(m,'detail',club)).length+' '+tr('with reviewed details','场有已核实详情');$('archiveResults').innerHTML=rows.map(m=>row(m,true)).join('')||'<p class="no-data">'+tr('No matches found for this evidence selection.','该资料筛选下未找到比赛。')+'</p>'}
function reference(m){return [...new Set(m.source_ids||[])].map(id=>{let s=D.sources[id];return s?'<a target="_blank" rel="noopener" href="'+esc(s.revision_url||s.url)+'">'+esc(s.name)+' · '+esc(id)+'</a>':''}).join('')}
function both(v){if(Array.isArray(v)&&v.length===2&&v.every(x=>x!==null&&x!==undefined))return v;if(v&&typeof v==='object'&&v.home!=null&&v.away!=null)return [v.home,v.away];return null}
const SIDES=['home','away'];
const STATS={shots:['Shots','射门'],shots_on_target:['On target','射正'],corners:['Corners','角球'],possession:['Possession','控球率','%'],shots_off_target:['Off target','射偏'],shots_blocked:['Blocked shots','射门被封堵'],blocked_shots:['Blocked shots','射门被封堵'],offsides:['Offsides','越位'],fouls:['Fouls','犯规'],yellow_cards:['Yellow cards','黄牌'],red_cards:['Red cards','红牌'],woodwork:['Woodwork','击中门框'],passes:['Passes','传球'],passes_completed:['Completed passes','成功传球'],pass_accuracy:['Pass accuracy','传球成功率','%'],saves:['Saves','扑救'],tackles:['Tackles','抢断'],clearances:['Clearances','解围'],interceptions:['Interceptions','拦截'],expected_goals:['Expected goals','预期进球'],xg:['Expected goals','预期进球'],big_chances:['Big chances','绝佳机会'],touches_in_box:['Touches in opposition box','对方禁区触球']};
const CORE_STATS=['shots','shots_on_target','corners','possession'];
const own=(o,k)=>Object.prototype.hasOwnProperty.call(o||{},k);
const overlayOf=m=>OVERLAY[m.id]||{};
function clubSide(m,id){return m.home_id===id?'home':m.away_id===id?'away':null}
function valueForSide(v,side){return Array.isArray(v)?v[side==='home'?0:1]:v&&typeof v==='object'?v[side]:null}
function numeric(v){return typeof v==='number'&&Number.isFinite(v)&&v>=0?v:null}
function statValues(m,k){let o=overlayOf(m);return own(o.statistics,k)?o.statistics[k]:m.statistics?.[k]}
function statValue(m,k,side){return numeric(valueForSide(statValues(m,k),side))}
function sideLineup(m,side){let o=overlayOf(m),v=own(o.lineups,side)?o.lineups[side]:m.lineups?.[side];return Array.isArray(v)?v.filter(p=>typeof p==='string'?p.trim():p&&typeof p.name==='string'&&p.name.trim()):[]}
function fullXI(m,side){let players=sideLineup(m,side);return players.length===11&&new Set(players.map(p=>typeof p==='string'?p:p.name)).size===11}
function formationFor(m,side){let o=overlayOf(m),source=o.formation||o.formations||{},v=own(source,side)?source[side]:m.formation?.[side];return typeof v==='string'&&v.trim()?v.trim():null}
function eventList(m){let o=overlayOf(m),v=own(o,'events')?o.events:m.events;return Array.isArray(v)?v.filter(e=>e&&e.minute!=null&&(e.description||e.zh)):[]}
function verifiedGoalless(m){const o=overlayOf(m);return complete(m)&&m.score.ft.every(v=>v===0)&&o.goalless_verified===true&&Array.isArray(o.events)&&o.events.length===0&&Boolean(fieldSource(m,'events'))}
function hasEventEvidence(m){return eventList(m).length>0||verifiedGoalless(m)}
function knownMetrics(m,sides=SIDES){return Object.keys(STATS).filter(k=>sides.some(side=>statValue(m,k,side)!==null))}
function complete(m){return m.status==='finished'&&Array.isArray(m.score?.ft)&&m.score.ft.length===2&&m.score.ft.every(v=>numeric(v)!==null)}
function evidenceSides(m,club){return club==='all'?SIDES:club==='focus'?SIDES.filter(s=>m.focus?.includes(m[s+'_id'])):SIDES.filter(s=>m[s+'_id']===club)}
function hasEvidence(m,kind,club='all'){
 const sides=evidenceSides(m,club);if(!sides.length)return false;
 const lineup=sides.some(s=>sideLineup(m,s).length),formation=sides.some(s=>formationFor(m,s)),stats=knownMetrics(m,sides).length>0,events=hasEventEvidence(m);
 if(kind==='lineup')return lineup;if(kind==='full-lineup')return sides.some(s=>fullXI(m,s));if(kind==='formation')return formation;if(kind==='statistics')return stats;if(kind==='events')return events;
 if(kind.startsWith('metric:'))return sides.some(s=>statValue(m,kind.slice(7),s)!==null);
 return kind==='all'||lineup||formation||stats||events||both(overlayOf(m).half_time)!=null;
}
function labelStat(k){const x=STATS[k];return x?tr(x[0],x[1]):esc(k)}
function evidenceOptions(){return ['all','detail','lineup','full-lineup','formation','statistics','events',...Object.keys(STATS).filter(k=>M.some(m=>SIDES.some(s=>statValue(m,k,s)!==null))).map(k=>'metric:'+k)]}
function evidenceLabel(v){return v.startsWith('metric:')?labelStat(v.slice(7)):{all:tr('All fixtures','全部赛程'),detail:tr('Any match detail','有比赛详情'),lineup:tr('Reported lineup','有首发名单'),'full-lineup':tr('Complete starting XI','完整首发十一人'),formation:tr('Formation','有阵型'),statistics:tr('Technical statistics','有技术统计'),events:tr('Match events','有比赛事件')}[v]||v}
function sortedFinished(rows){return rows.filter(complete).sort((a,b)=>(a.kickoff_utc||a.date).localeCompare(b.kickoff_utc||b.date)||a.id.localeCompare(b.id))}
function exhibitionPick(rows){const candidates=sortedFinished(rows);const score=m=>[SIDES.filter(s=>fullXI(m,s)).length,SIDES.filter(s=>formationFor(m,s)).length,knownMetrics(m).length,eventList(m).length];return candidates.sort((a,b)=>{const x=score(a),y=score(b);for(let i=0;i<x.length;i++)if(x[i]!==y[i])return y[i]-x[i];return (b.kickoff_utc||b.date).localeCompare(a.kickoff_utc||a.date)})[0]||null}
function sourceURL(value,side){
 if(!value)return null;if(Array.isArray(value))return value.map(x=>sourceURL(x,side)).find(Boolean)||null;
 if(typeof value==='object'){if(value.url||value.revision_url)return sourceURL(value.revision_url||value.url,side);if(side&&own(value,side))return sourceURL(value[side],side);return null;}
 if(typeof value!=='string')return null;let d=D.sources[value];if(d)return sourceURL(d.revision_url||d.url,side);
 try{const u=new URL(value);return u.protocol==='https:'?u.href:null}catch{return null}
}
function fieldSource(m,key,side){
 const o=overlayOf(m),stats=own(STATS,key);
 const fromOverlay=stats?own(o.statistics,key):key==='lineups'?own(o.lineups,side):key==='formation'?own(o.formation||o.formations,side):own(o,key);
 const field=stats?'statistics':key==='half_time'?'halftime':key;
 if(!fromOverlay)return sourceURL(stats?m.provenance?.statistics?.[key]||m.provenance?.statistics:m.provenance?.[field],side);
 const names=stats?[o.statistics_sources?.[key],o.stat_sources?.[key],o.field_sources?.statistics?.[key],o.sources?.statistics?.[key],o.field_sources?.[key],o.sources?.[key],o[key+'_source'],o.statistics_source,o.stats_source]:[o.field_sources?.[key],o.sources?.[key],o[key+'_source']];
 if(key==='lineups')names.push(o.lineup_source,o.report);if(key==='formation')names.push(o.formations_source,o.report);if(key==='events'||key==='half_time')names.push(o.report);
 const specific=names.map(x=>sourceURL(x,side)).find(Boolean);if(specific)return specific;
 return null;
}
function refLink(url,label=tr('Source ↗','来源 ↗')){return url?'<a class="field-ref" href="'+esc(url)+'" target="_blank" rel="noopener">'+esc(label)+'</a>':''}
function fieldRefs(m,key,sides=SIDES){let found=sides.map(s=>[s,fieldSource(m,key,s)]).filter(x=>x[1]);if(!found.length)return '';if(found.every(x=>x[1]===found[0][1]))return refLink(found[0][1]);return found.map(([s,u])=>refLink(u,s==='home'?tr('Home ↗','主队 ↗'):tr('Away ↗','客队 ↗'))).join(' ')}
function eventMinute(v){let match=String(v).match(/^(\d+)(?:\+(\d+))?/);return match?[Number(match[1]),Number(match[2]||0)]:[999,0]}
function matchPitch(m){
 const lineup=Object.fromEntries(SIDES.map(s=>[s,sideLineup(m,s)])),formation=Object.fromEntries(SIDES.map(s=>[s,formationFor(m,s)]));
 const has=SIDES.some(s=>lineup[s].length||formation[s]);
 if(!has)return '<p class="no-data">'+tr('Starting XI and formation are unavailable in the reviewed snapshot. No synthetic tactical board is drawn.','已核查快照暂无首发及阵型，不绘制虚构战术站位。')+'</p>';
 const positionSource=sourceURL(overlayOf(m).positions_source||overlayOf(m).position_source||m.provenance?.positions);
 const hasPitch=Boolean(positionSource)&&SIDES.every(s=>fullXI(m,s)&&formation[s]&&lineup[s].every(p=>typeof p==='object'&&Number.isFinite(p.x)&&Number.isFinite(p.y)&&p.x>=0&&p.x<=100&&p.y>=0&&p.y<=100));
 const note=hasPitch?tr('Source-reported schematic starting positions, not player tracking.','来源公布的示意首发站位，并非球员追踪数据。'):tr('Only the reported players and formations are shown. A formation does not establish individual positions; list order is not tactical placement.','只展示来源公布的名单及阵型。阵型不代表个人实际站位，名单顺序亦非战术站位。');
 let list='<p class="evidence-note">'+note+(hasPitch?refLink(positionSource):'')+'</p>';
 if(hasPitch)list+='<div class="pitch">'+SIDES.flatMap(s=>lineup[s]).map(p=>'<span class="player" style="left:'+p.x+'%;top:'+p.y+'%">'+esc(p.name)+'</span>').join('')+'</div>';
 list+='<div class="lineup-grid">'+SIDES.map(side=>{let players=lineup[side],f=formation[side];return '<div class="lineup-side" data-side="'+side+'"><h4>'+team(m[side])+'</h4><p class="lineup-formation">'+tr('Formation','阵型')+' · <strong>'+esc(f||'—')+'</strong> '+(f?refLink(fieldSource(m,'formation',side)):'')+'</p>'+(players.length?'<p class="lineup-label">'+(fullXI(m,side)?tr('Starting XI','首发十一人'):tr('Reported players','已公布球员'))+' · '+players.length+' '+refLink(fieldSource(m,'lineups',side))+'</p><ol>'+players.map(p=>'<li>'+esc(typeof p==='string'?p:p.name)+'</li>').join('')+'</ol>':'<p class="no-data">'+tr('Starting lineup not available.','暂无首发名单。')+'</p>')+'</div>'}).join('')+'</div>';
 return list;
}
function clubAccent(id){return id==='manchester-city'?' city':id==='manchester-united'?' united':''}
function renderMatch(){
 if(!$('matchDetail'))return;let m=byId.get(selected);if(!m)return;const o=overlayOf(m),sourceDate=m.kickoff_utc?m.kickoff_utc.replace('T',' ').replace(/(:00)?Z$/,' UTC'):tr('Kickoff time not published','未公布开球时间');
 const events=eventList(m).slice().sort((a,b)=>{let x=eventMinute(a.minute),y=eventMinute(b.minute);return x[0]-y[0]||x[1]-y[1]});
 const eventRows=events.map(e=>'<p class="event">'+esc(e.minute)+'′ · '+esc(zh?(e.zh||e.description):(e.description||e.zh))+(SIDES.includes(e.side)?'<small class="event-team">'+team(m[e.side])+'</small>':'')+'</p>').join('');
 const keys=[...CORE_STATS,...knownMetrics(m).filter(k=>!CORE_STATS.includes(k))];
 const statrows=keys.map(k=>{
  const values=SIDES.map(s=>statValue(m,k,s)),[a,b]=values,fmt=v=>v===null?'—':esc(v)+(STATS[k]?.[2]||'');
  let bars=a!==null&&b!==null&&a+b>0?'<div class="statbar '+(m.home_id==='manchester-united'?'united':m.away_id==='manchester-united'?'united-away':'')+'" aria-hidden="true"><i style="width:'+100*a/(a+b)+'%"></i><i style="width:'+100*b/(a+b)+'%"></i></div>':'';
  return '<div class="statline" data-metric="'+k+'"><span data-side="home">'+fmt(a)+'</span><span>'+labelStat(k)+'<small class="stat-source">'+fieldRefs(m,k,SIDES.filter((_,i)=>values[i]!==null))+'</small></span><span data-side="away">'+fmt(b)+'</span></div>'+bars;
 }).join('');
 const half=both(own(o,'half_time')?o.half_time:m.score?.ht);let method=o.half_time_method;
 if(!method&&own(o,'half_time')&&/half.time[^.]*derived/i.test(o.stats_note||''))method='derived';
 const halfLabel=method==='derived'?tr(' (derived from reported events)','（据已公布事件推算）'):method==='reported'?tr(' (reported)','（来源公布）'):'';
 const note=o.stats_note_zh&&zh?o.stats_note_zh:o.stats_note;
 const nXI=SIDES.filter(side=>fullXI(m,side)).length,nForm=SIDES.filter(side=>formationFor(m,side)).length,nStats=knownMetrics(m).length;
 const coverage='<div class="match-coverage">'+[[nXI+'/2',tr('starting XIs','首发名单')],[nForm+'/2',tr('formations','阵型')],[nStats,tr('verified metrics','项技术指标')],[events.length,tr('recorded events','项比赛事件')]].map(([n,label])=>'<span><strong>'+n+'</strong> '+label+'</span>').join('')+'</div>';
 const chronology='<section class="match-chronology"><div class="chronology-head"><h3>'+tr('Match chronology','比赛事件')+'</h3>'+fieldRefs(m,'events')+'</div>'+(eventRows?'<div class="event-track">'+eventRows+'</div>':verifiedGoalless(m)?'<p class="evidence-note" data-goalless="verified">'+tr('Verified goalless draw (0–0). No goals to place on the timeline; other event minutes are not recorded.','已核实的0–0平局：进球时间线为空；其他事件的分钟未记录。')+'</p>':'<p class="no-data">'+tr('No verified event-by-minute record is published in this snapshot.','快照暂无已核实的逐分钟比赛事件。')+'</p>')+'</section>';
 $('matchDetail').innerHTML='<p class="detail-meta"><span class="badge">'+cp(m.competition)+'</span> · '+round(m)+' · '+status(m)+'</p><div class="fixture-title"><div class="tname'+clubAccent(m.home_id)+'">'+badge(m.home_id,'large')+'<span>'+team(m.home)+'</span></div><strong class="score">'+score(m)+'</strong><div class="tname'+clubAccent(m.away_id)+'">'+badge(m.away_id,'large')+'<span>'+team(m.away)+'</span></div></div><p class="detail-meta">'+esc(m.date)+' · '+esc(sourceDate)+(half?' · '+tr('Half-time','半场')+' '+half.join('–')+halfLabel+' '+fieldRefs(m,'half_time'):'')+(m.score?.penalties?' · '+tr('Penalties','点球')+' '+m.score.penalties.join('–'):'')+'</p>'+coverage+chronology+'<div class="detail-grid"><div><h3>'+tr('Lineups and formation','首发与阵型')+'</h3>'+matchPitch(m)+'</div><div><h3>'+tr('Match statistics','比赛统计')+'</h3>'+statrows+'<p class="no-data">'+tr('— = not published / unavailable. A reported zero is shown as 0. No zero-filled comparisons.','— 表示来源未公布或无可用数据；实际公布的零显示为 0，不以零填补缺失。')+'</p>'+(note?'<p class="evidence-note">'+(zh&&!o.stats_note_zh?tr('Source note: ','来源原文（英文）：'):'')+esc(note)+'</p>':'')+'</div></div><div class="sourcelist">'+reference(m)+refLink(sourceURL(o.report),tr('Official club report','俱乐部官方报道'))+refLink(sourceURL(o.stats_source),tr('Official match statistics','官方比赛统计'))+refLink(sourceURL(m.reference_url),tr('Match reference','比赛原始来源'))+([...new Set((o.other_sources||[]).map(x=>sourceURL(x)).filter(Boolean))].map(u=>refLink(u,tr('Additional verified source','其他已核实来源'))).join(''))+'</div>';
}
function sampleCoverage(rows,id){
 const completed=sortedFinished(rows), side=m=>clubSide(m,id);
 const lineups=completed.filter(m=>fullXI(m,side(m))).length;
 const formations=completed.filter(m=>formationFor(m,side(m))).length;
 const statistics=completed.filter(m=>knownMetrics(m,[side(m)]).length).length;
 const events=completed.filter(hasEventEvidence).length;
 return {completed,lineups,formations,statistics,events};
}
function sources(){
 if(!$('sourceList'))return;
 const withDetails=M.filter(m=>hasEvidence(m,'detail'));
 const fullLineups=M.filter(m=>SIDES.some(s=>fullXI(m,s))).length;
 const statMatches=M.filter(m=>knownMetrics(m).length).length;
 const formationMatches=M.filter(m=>SIDES.some(s=>formationFor(m,s))).length;
 $('snapshot').textContent=tr('Snapshot UTC: ','快照 UTC：')+D.snapshot_utc+' · '+M.length+' '+tr('published fixtures','场已公布比赛')+' · '+withDetails.length+' '+tr('with detailed evidence','场有比赛详情')+' · '+fullLineups+' '+tr('with ≥1 starting XI','场至少一队有首发')+' · '+statMatches+' '+tr('with technical statistics','场有技术统计')+' · '+formationMatches+' '+tr('with formation','场有阵型');
 const detailSummary=['manchester-city','manchester-united'].map(id=>{const c=sampleCoverage(M.filter(m=>matchClub(m,id)),id);return '<span class="source-coverage-row">'+team(id==='manchester-city'?'Manchester City':'Manchester United')+' · '+c.completed.length+' '+tr('completed','场完赛')+' · '+c.lineups+' '+tr('starting XIs','场本队首发')+' · '+c.statistics+' '+tr('technical records','场本队技术统计')+' · '+c.events+' '+tr('event records','场事件记录')+'</span>'}).join('');
 $('sourceCoverage').innerHTML=detailSummary;
 $('sourceList').innerHTML=Object.entries(D.sources).map(([id,s])=>'<li><a href="'+esc(s.revision_url||s.url)+'" target="_blank" rel="noopener">'+esc(s.name)+' · '+esc(id)+'</a> · <a href="'+esc(s.license_url)+'" target="_blank" rel="noopener">'+esc(s.license)+'</a></li>').join('');
 $('license').innerHTML=tr('Compiled dataset: ','汇编数据：')+'<a href="'+esc(D.license_url)+'" target="_blank" rel="noopener">CC BY-SA 4.0</a> · '+tr('Original OpenFootball source remains CC0.','OpenFootball 原始数据仍为 CC0。')+' <a href="'+root+'fixtures.json" download>'+tr('Download source snapshot JSON','下载数据快照 JSON')+'</a>';
}
function refresh(){document.documentElement.lang=zh?'zh-Hans':'en';document.querySelectorAll('[data-t]').forEach(e=>e.textContent=tr(...dict[e.dataset.t]));$('language-label').textContent=zh?'EN':'中';$('language').setAttribute('aria-label',zh?'Switch to English':'切换为中文');$('explore-return').href=zh?'https://explore.light-year.space/zh/':'https://explore.light-year.space/';$('explore-return').setAttribute('aria-label',tr('Return to Explore','返回互动探索'));$('navigation').setAttribute('aria-label',tr('Section navigation','章节导航'));$('menu-toggle').setAttribute('aria-label',tr('Navigation menu','导航菜单'));controls();if(route==='archive'){for(const [key,id] of [['competition','archiveFilter'],['club','archiveClub'],['evidence','archiveEvidence']]){const v=query.get(key);if(v&&[...$(id).options].some(o=>o.value===v))$(id).value=v}}rail('manchester-city','cityRail','cityRec');rail('manchester-united','unitedRail','unitedRec');renderCalendar();renderArchive();renderMatch();sources()}
$('language').onclick=()=>{let dest=document.body.dataset.other;location.href=dest+location.search+location.hash};if($('railFilter'))$('railFilter').onchange=()=>{rail('manchester-city','cityRail','cityRec');rail('manchester-united','unitedRail','unitedRec')};['calendarFilter','calendarClub'].forEach(id=>{if($(id))$(id).onchange=renderCalendar});['archiveFilter','archiveClub','archiveEvidence'].forEach(id=>{if($(id))$(id).onchange=()=>{archiveQuery();renderArchive()}});if($('search'))$('search').oninput=renderArchive;
function shift(n){let d=new Date(month+'-01T00:00:00Z');d.setUTCMonth(d.getUTCMonth()+n);let next=d.toISOString().slice(0,7);if(next<'2026-07'||next>'2027-06')return;month=next;day=month+'-01';renderCalendar()}if($('prev'))$('prev').onclick=()=>shift(-1);if($('next'))$('next').onclick=()=>shift(1);document.body.addEventListener('click',e=>{let a=e.target.closest('[data-match]'),d=e.target.closest('[data-day]');if(a){if(route!=='archive'){location.href=archiveURL(a.dataset.match);return}selected=a.dataset.match;let q=new URLSearchParams(location.search);q.set('match',selected);history.replaceState(null,'','?'+q.toString()+'#match');renderMatch();if(matchMedia('(max-width:900px)').matches&&$('archiveIndex'))$('archiveIndex').open=false;document.querySelector('#match').focus({preventScroll:true});document.querySelector('#match').scrollIntoView({behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'})}if(d){day=d.dataset.day;renderCalendar()}});
let activeTeam=new URLSearchParams(location.search).get('team')||'manchester-city';
function scopeSeason(value,write=true){if(route!=='season')return;activeTeam=['manchester-city','manchester-united','all'].includes(value)?value:'manchester-city';document.querySelectorAll('[data-team]').forEach(b=>{if(b.tagName==='BUTTON')b.setAttribute('aria-pressed',String(b.dataset.team===activeTeam))});let cityRail=$('cityRail')?.closest('.rail'),unitedRail=$('unitedRail')?.closest('.rail');if(cityRail)cityRail.hidden=activeTeam==='manchester-united';if(unitedRail)unitedRail.hidden=activeTeam==='manchester-city';document.querySelector('.rail-layout')?.classList.toggle('single',activeTeam!=='all');if(write){let q=new URLSearchParams(location.search);q.set('team',activeTeam);history.replaceState(null,'','?'+q.toString()+location.hash)}}
document.querySelectorAll('button[data-team]').forEach(b=>b.onclick=()=>scopeSeason(b.dataset.team));
function teamRecord(rows,id){let c={P:0,W:0,D:0,L:0,GF:0,GA:0,GD:0,pW:0,pL:0,pending:0};for(let m of rows){if(m.status!=='finished'||!m.score?.ft){c.pending++;continue}let [a,b]=m.score.ft,home=m.home_id===id,g=home?a:b,v=home?b:a;c.P++;c.GF+=g;c.GA+=v;c[g===v?'D':g>v?'W':'L']++;if(m.score.penalties){let [x,y]=m.score.penalties;if(x!==y)c[(home?x>y:y>x)?'pW':'pL']++}}c.GD=c.GF-c.GA;return c}
function archiveFiltered(club,competition,evidence){let q=new URLSearchParams({club,competition,evidence});return root+(zh?'zh/':'')+'archive/?'+q+'#archive'}
function formChart(rows,id){
 const recent=sortedFinished(rows).slice(-5),max=Math.max(1,...recent.flatMap(m=>m.score.ft));
 if(!recent.length)return '<div class="form-section"><h3>'+tr('Recent form','近期走势')+'</h3><p class="no-data">'+tr('No completed matches in this competition.','该赛事暂无已完赛比赛。')+'</p></div>';
 return '<div class="form-section"><h3>'+tr('Recent form · last five completed matches','近期走势 · 最近五场完赛')+'</h3><p class="subtle">'+tr('Club perspective · goals for / against. Click any result to open its record.','本队视角 · 进球／失球。点击赛果进入逐场档案。')+'</p><div class="form-chart" data-sample="'+recent.length+'">'+recent.map(m=>{let home=clubSide(m,id)==='home',gf=m.score.ft[home?0:1],ga=m.score.ft[home?1:0],opp=home?m.away:m.home,r=result(m,id),title=team(opp);return '<button class="form-game '+r+'" data-match="'+esc(m.id)+'" title="'+title+'" aria-label="'+esc(m.date)+' · '+title+' · '+gf+' – '+ga+' · '+r+'"><span class="form-date">'+esc(m.date.slice(5))+'</span><span class="form-bars" aria-hidden="true"><i class="gf" style="height:'+100*gf/max+'%"></i><i class="ga" style="height:'+100*ga/max+'%"></i></span><strong>'+gf+' – '+ga+' <b class="form-result '+r+'">'+r+'</b></strong><span class="form-opponent">'+badge(home?m.away_id:m.home_id)+'<span>'+title+'</span></span></button>'}).join('')+'</div><div class="form-legend"><span><i class="gf"></i>'+tr('Goals for','进球')+'</span><span><i class="ga"></i>'+tr('Goals against','失球')+'</span></div></div>';
}
function sampleTable(rows,id,choice){
 const c=sampleCoverage(rows,id),completed=c.completed,n=completed.length,side=m=>clubSide(m,id),opponent=m=>side(m)==='home'?'away':'home';
 const metrics=[...CORE_STATS,...Object.keys(STATS).filter(k=>!CORE_STATS.includes(k)&&completed.some(m=>statValue(m,k,side(m))!==null))];
 const mean=(values,key)=>values.length?(values.reduce((a,b)=>a+b,0)/values.length).toFixed(1)+(STATS[key]?.[2]||''):'—';
 const rowsHtml=metrics.map(k=>{let observed=completed.filter(m=>statValue(m,k,side(m))!==null),values=observed.map(m=>statValue(m,k,side(m))),paired=observed.filter(m=>statValue(m,k,opponent(m))!==null),others=paired.map(m=>statValue(m,k,opponent(m)));return '<tr data-stat="'+k+'"><th scope="row">'+(observed.length?'<a href="'+esc(archiveFiltered(id,choice,'metric:'+k))+'">'+labelStat(k)+' ↗</a>':labelStat(k))+'</th><td data-sample="'+observed.length+'">'+observed.length+' / '+n+'</td><td data-mean="'+esc(mean(values,k))+'">'+esc(mean(values,k))+'</td><td>'+esc(mean(others,k))+' <small>(' +paired.length+' '+tr('matches','场')+')</small></td></tr>'}).join('');
 return '<div class="team-evidence"><div class="evidence-heading"><div><h3>'+tr('Reviewed match evidence','已核实比赛资料')+'</h3><p class="subtle">'+tr('Completed matches only, within the selected competition. Counts are based on this club’s own published fields.','仅统计当前赛事筛选下已完赛比赛，按本队已公布字段计数。')+'</p></div><a class="text-link" href="'+esc(archiveFiltered(id,choice,'detail'))+'">'+tr('Browse detailed matches →','查看详细比赛 →')+'</a></div><div class="coverage-strip">'+[[tr('Starting XIs','完整首发'),c.lineups,'lineup'],[tr('Formations','阵型'),c.formations,'formation'],[tr('Technical stats','技术统计'),c.statistics,'statistics'],[tr('Match events','比赛事件'),c.events,'events']].map(([label,v,f])=>'<a href="'+esc(archiveFiltered(id,choice,f==='lineup'?'full-lineup':f))+'" data-coverage="'+f+'"><strong>'+v+' <small>/ '+n+'</small></strong><span>'+label+'</span></a>').join('')+'</div><div class="sample-table-wrap"><table class="sample-table"><caption>'+tr('Technical statistics · observed sample means','技术统计 · 已知样本均值')+'</caption><thead><tr><th scope="col">'+tr('Metric','指标')+'</th><th scope="col">'+tr('Sample / completed','样本／完赛')+'</th><th scope="col">'+tr('Club mean','本队均值')+'</th><th scope="col">'+tr('Opponent mean · paired','对手均值 · 配对')+'</th></tr></thead><tbody>'+rowsHtml+'</tbody></table></div><p class="subtle sample-note">'+tr('Means are calculated only from observed club values. Opponent means use the subset with both values reported; sample sizes can differ. These are not full-season estimates; source definitions may differ. A zero published by a source is real; — means no observation.','均值只使用本队已公布的观测值。对手均值只使用双方均有数据的配对样本，样本数可不同。这不是全赛季估计，来源统计口径可能不同。公布的 0 为真实零；— 表示无观测。')+'</p></div>';
}
function teamPage(){if(route!=='team')return;let id=document.body.dataset.team,choice=$('teamFilter').value||'all';let all=M.filter(m=>matchClub(m,id)),rows=all.filter(m=>matchComp(m,choice));let c=teamRecord(rows,id);let denom=Math.max(1,c.P),goals=Math.max(1,c.GF,c.GA);let graph='<div class="team-diagrams"><div><h3>'+tr('Results composition','赛果构成')+'</h3><div class="result-composition" role="img" aria-label="'+esc(c.W+' W, '+c.D+' D, '+c.L+' L')+'">'+[['W',c.W],['D',c.D],['L',c.L]].map(([k,v])=>'<span class="segment '+k+'" style="width:'+100*v/denom+'%">'+(v?v:'')+'</span>').join('')+'</div><p class="subtle">'+tr('Win / draw / loss by published final score','按公布终场比分：胜／平／负')+'</p></div><div><h3>'+tr('Goals balance','进失球对比')+'</h3>'+[[tr('For','进球'),c.GF,'gf'],[tr('Against','失球'),c.GA,'ga']].map(([label,v,k])=>'<div class="goals-line"><span>'+label+'</span><div class="goals-track"><i class="'+k+'" style="width:'+100*v/goals+'%"></i></div><strong>'+v+'</strong></div>').join('')+'</div></div>';$('teamSummary').innerHTML=[['P',tr('Played','已赛')],['W',tr('Won','胜')],['D',tr('Drawn','平')],['L',tr('Lost','负')],['GF',tr('Goals for','进球')],['GA',tr('Goals against','失球')],['GD',tr('Goal difference','净胜球')]].map(([key,label])=>'<div class="team-metric"><strong>'+c[key]+'</strong><span>'+label+'</span></div>').join('')+graph;let comps=['all',...new Set(all.map(m=>m.competition))];$('competitionTable').innerHTML=comps.map(comp=>{let r=teamRecord(all.filter(m=>matchComp(m,comp)),id);return '<tr><th>'+cp(comp)+'</th>'+['P','W','D','L','GF','GA','GD'].map(k=>'<td>'+r[k]+'</td>').join('')+'<td>'+r.pW+' / '+r.pL+'</td></tr>'}).join('');let covered=sampleCoverage(rows,id);$('clubFeature').innerHTML='<div class="club-feature-record"><span class="feature-played"><strong>'+c.P+'</strong> '+tr('played','场已赛')+'</span><span>'+c.W+' '+tr('win','胜')+' · '+c.D+' '+tr('draw','平')+' · '+c.L+' '+tr('loss','负')+'</span></div>'+formChart(rows,id);$('teamCoverage').textContent=tr('Completed in the selected competition: ','当前赛事已完赛：')+covered.completed.length+tr(' · upcoming/unconfirmed: ',' · 待赛／未确认：')+c.pending;$('teamEvidence').innerHTML=sampleTable(rows,id,choice);rail(id,'teamRail','teamRecord')}
function heroFixture(m,kind){if(!m)return '';const upcoming=kind==='next',time=m.kickoff_utc?m.kickoff_utc.slice(11,16)+' UTC':tr('Kickoff TBC','开球待公布');return '<button type="button" class="hero-fixture" data-match="'+esc(m.id)+'"><span class="hero-fixture-label">'+(upcoming?tr('NEXT FIXTURE','下一场比赛'):tr('LATEST RESULT','最近赛果'))+'</span><span class="hero-fixture-teams"><span>'+badge(m.home_id,'medium')+'<span>'+team(m.home)+'</span></span><strong>'+ (upcoming?tr('vs','对阵'):score(m))+'</strong><span>'+badge(m.away_id,'medium')+'<span>'+team(m.away)+'</span></span></span><span class="hero-fixture-date">'+esc(m.date)+' · '+cp(m.competition)+(upcoming?' · '+esc(time):'')+' <b>→</b></span></button>'}
function homeOverview(){if(!$('recentMatches'))return;let near=M.filter(m=>m.focus?.length),asof=D.snapshot_utc.slice(0,10), recent=near.filter(x=>x.status==='finished'&&x.date<=asof).slice(-4).reverse(),upcoming=near.filter(x=>x.status==='scheduled'&&x.date>=asof).slice(0,4);$('heroProgramme').innerHTML=heroFixture(near.find(m=>m.status==='scheduled'&&m.date>=asof&&m.focus?.includes('manchester-city'))||upcoming[0],'next')+heroFixture(recent[0],'result');$('recentMatches').innerHTML=recent.map(row).join('');$('upcomingMatches').innerHTML=upcoming.map(row).join('');for(let [id,out] of [['manchester-city','cityOverview'],['manchester-united','unitedOverview']]){let matches=M.filter(m=>matchClub(m,id)&&matchComp(m,'premier-league')),c={W:0,D:0,L:0,future:0};matches.forEach(m=>c[result(m,id)]++);$(out).closest('.clubbrief').querySelector('h3').insertAdjacentHTML('afterbegin',badge(id,'large'));$(out).innerHTML='<span class="record-main">'+(c.W+c.D+c.L)+' / '+matches.length+'</span><span class="record-label">'+tr('Premier League played','英超已进行')+'</span><div class="record-detail">'+c.W+' '+tr('won','胜')+' · '+c.D+' '+tr('drawn','平')+' · '+c.L+' '+tr('lost','负')+'</div><div class="recent-form">'+matches.filter(m=>m.status==='finished').slice(-5).map(m=>'<span class="form-node '+result(m,id)+'">'+result(m,id)+'</span>').join('')+'</div>'}$('homeSnapshot').textContent=tr('Verified snapshot: ','数据快照：')+D.snapshot_utc+' · '+M.length+tr(' published fixtures',' 场已公布比赛')}
const canvas=$('sky'),ctx=canvas.getContext('2d'),reduce=matchMedia('(prefers-reduced-motion: reduce)');let paused=reduce.matches,w,h,frame=0,sparks=[],elapsed=0,last=0;
function size(){w=innerWidth;h=innerHeight;let d=Math.min(devicePixelRatio,2);canvas.width=w*d;canvas.height=h*d;ctx.setTransform(d,0,0,d,0,0)}size();addEventListener('resize',size);
function glow(x,y,r,a=0.13,color='191,225,255'){let g=ctx.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,'rgba('+color+','+a+')');g.addColorStop(1,'rgba('+color+',0)');ctx.fillStyle=g;ctx.fillRect(x-r,y-r,r*2,r*2)}
function arc(cx,cy,rx,ry,phase,opacity=.55){ctx.save();ctx.translate(cx,cy);ctx.scale(1,ry/rx);let a=phase*2*Math.PI,l=1.25;for(let i=0;i<36;i++){let q=i/36;ctx.strokeStyle='rgba(203,235,255,'+(opacity*q*q)+')';ctx.lineWidth=2.2;ctx.beginPath();ctx.arc(0,0,rx,a-l+q*l,a-l+(i+1)/36*l);ctx.stroke()}ctx.restore();glow(cx+rx*Math.cos(a),cy+ry*Math.sin(a),26,opacity*.45)}
let sceneMap=null;
function updateSceneMap(){const scene=document.querySelector('.scene'),style=getComputedStyle(scene),paint=getComputedStyle(scene,'::before'),pad=.05,bw=w*(1+pad*2),bh=h*(1+pad*2),k=Math.max(bw/1672,bh/941),px=parseFloat(style.getPropertyValue('--scene-position'))/100||.5;let matrix=new DOMMatrixReadOnly(paint.transform==='none'?undefined:paint.transform);sceneMap={k,aw:1672*k,ah:941*k,left:-pad*w+(bw-1672*k)*px,top:-pad*h+(bh-941*k)*.5,scale:matrix.a,tx:matrix.e,ty:matrix.f}};
function art(x,y){const a=sceneMap||{k:Math.max(w/1672,h/941),aw:w,ah:h,left:0,top:0,scale:1,tx:0,ty:0};return{x:w/2+(a.left+x*a.aw-w/2)*a.scale+a.tx,y:h/2+(a.top+y*a.ah-h/2)*a.scale+a.ty,k:a.k*a.scale}}
function pathPoint(points,t){let max=points.length-1,u=Math.max(0,Math.min(.999999,t))*max,i=Math.floor(u),f=u-i,a=points[i],b=points[i+1];return art(a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f)}
function travel(points,t,color,amp=1){let q=(t%1+1)%1,span=.27;for(let i=0;i<42;i++){let a=q-span+i/42*span,b=q-span+(i+1)/42*span;if(b<0||a>1)continue;let p=pathPoint(points,Math.max(0,a)),n=pathPoint(points,Math.min(.999999,b)),f=(i+1)/42;ctx.lineWidth=(1.5+f*1.8)*p.k;ctx.lineCap='round';ctx.strokeStyle='rgba('+color+','+(.78*f*f*amp)+')';ctx.shadowBlur=14*p.k;ctx.shadowColor='rgba('+color+',.64)';ctx.beginPath();ctx.moveTo(p.x,p.y);ctx.lineTo(n.x,n.y);ctx.stroke()}ctx.shadowBlur=0;let p=pathPoint(points,q);glow(p.x,p.y,65*p.k,.16*amp);ctx.fillStyle='rgba('+color+',.92)';ctx.beginPath();ctx.arc(p.x,p.y,2.4*p.k,0,Math.PI*2);ctx.fill()}
function draw(t){requestAnimationFrame(draw);if(paused){last=t;return}if(t-frame<33)return;elapsed+=last?Math.min(80,t-last)/1000:.033;last=t;frame=t;ctx.clearRect(0,0,w,h);updateSceneMap();let s=elapsed;
 if(route==='home'){const water=[[.47,.70],[.49,.76],[.56,.83],[.64,.89],[.69,.97]],blue=[[.55,.71],[.58,.78],[.59,.85],[.61,.90]];travel(water,s*.17+.15,'230,180,111',.26);travel(blue,s*.14+.33,'142,202,245',.24);for(const [x,y,r] of [[.144,.82,60],[.756,.60,47],[.919,.55,55]]){const p=art(x,y);glow(p.x,p.y,r*p.k,.09+.025*Math.sin(s*.9+x),'255,198,113')}const moon=art(.72,.23);glow(moon.x,moon.y,70*moon.k,.045+.017*Math.sin(s*.65),'224,221,242');}
 if(route==='season'){// the two reflections follow the actual painted canal, with the City current dominant.
 let blue=[[.21,.99],[.31,.88],[.43,.81],[.55,.76],[.60,.73],[.58,.71],[.49,.69]],red=[[.99,.87],[.96,.79],[.90,.73],[.85,.70],[.86,.68],[.90,.67]];
 travel(blue,s*.32+.12,'169,223,255',document.body.dataset.team==='manchester-united'?.50:1);travel(red,s*.25+.3,'235,158,174',document.body.dataset.team==='manchester-united'?1:.45);let b=pathPoint(blue,(s*.32+.12)%1);glow(b.x,b.y,95*b.k,.14);}
 if(route==='team'){
 const city=document.body.dataset.team==='manchester-city';
 const lamps=city?[[.53,.46],[.60,.41],[.69,.393],[.77,.385],[.84,.403]]:[[.20,.35],[.24,.39],[.29,.44],[.37,.47],[.55,.47],[.67,.47],[.72,.43],[.82,.34]];
 travel(lamps,s*.27+.12,'220,240,255',.83);const lit=pathPoint(lamps,(s*.27+.12)%1);glow(lit.x,lit.y,115*lit.k,.13);
 if(city){const water=[[.36,.69],[.40,.76],[.46,.80],[.55,.86],[.65,.90]];travel(water,s*.21+.24,'166,220,255',.38);const moon=art(.806,.107);glow(moon.x,moon.y,73*moon.k,.07+.035*Math.sin(s*1.1))}
 else{for(const x of [.10,.90]){const wall=art(x,.34);glow(wall.x,wall.y,45*wall.k,.07+.024*Math.sin(s*.9+x))}}
 }
 if(route==='calendar'){const reflections=[[.448,.777],[.425,.815],[.414,.864],[.432,.905],[.465,.985]];travel(reflections,s*.15+.21,'244,189,108',.31);const rails=[[.535,.743],[.497,.775],[.482,.831],[.514,.892],[.575,.98]];travel(rails,s*.13+.57,'181,207,246',.23);for(const [x,y,r] of [[.26,.625,73],[.355,.658,38],[.652,.65,41],[.748,.617,51],[.901,.545,62]]){const lamp=art(x,y);glow(lamp.x,lamp.y,r*lamp.k,.09+.03*Math.sin(s*.9+x*9),'255,192,105')}const clock=art(.864,.271);glow(clock.x,clock.y,61*clock.k,.055+.017*Math.sin(s*.7),'255,211,135');}
 if(route==='archive'){const water=[[.675,.50],[.65,.545],[.638,.58],[.65,.61],[.66,.65]];travel(water,s*.17+.14,'221,178,113',.34);const lamp=art(.84,.56),moon=art(.66,.177);glow(lamp.x,lamp.y,96*lamp.k,.10+.035*Math.sin(s*.72),'255,200,126');glow(moon.x,moon.y,68*moon.k,.07+.02*Math.sin(s*.9),'212,221,255');}
let now=performance.now()/1000;sparks=sparks.filter(p=>now-p.t<.85);sparks.forEach(p=>{let q=now-p.t;glow(p.x,p.y,10+q*28,.3*(1-q))})}requestAnimationFrame(draw);
function motion(){document.body.classList.toggle('paused',paused);$('motion').setAttribute('aria-pressed',String(paused));$('motion').querySelector('path').setAttribute('d',paused?'M8 5l12 7-12 7z':'M9 5v14M15 5v14');$('motion').setAttribute('aria-label',paused?tr('Resume animation','继续动画'):tr('Pause animation','暂停动画'))}$('motion').onclick=()=>{paused=!paused;motion()};reduce.addEventListener('change',e=>{paused=e.matches;motion()});document.body.addEventListener('pointerdown',e=>{if(!paused&&!e.target.closest('button,a,input,select,summary'))sparks.push({x:e.clientX,y:e.clientY,t:performance.now()/1000})});
function closeMenu(){ $('masthead').classList.remove('nav-open');$('menu-toggle').setAttribute('aria-expanded','false');$('menu-toggle').querySelector('path').setAttribute('d','M2.5 6h19m-19 6h19m-19 6h19') }$('menu-toggle').onclick=()=>{let open=$('masthead').classList.toggle('nav-open');$('menu-toggle').setAttribute('aria-expanded',String(open));$('menu-toggle').querySelector('path').setAttribute('d',open?'m5 5 14 14M5 19 19 5':'M2.5 6h19m-19 6h19m-19 6h19')};document.addEventListener('keydown',e=>{if(e.key==='Escape'&&$('masthead').classList.contains('nav-open')){closeMenu();$('menu-toggle').focus({preventScroll:true})}});$('navigation').addEventListener('click',e=>{if(e.target.closest('a'))closeMenu()});function scrollMast(){ $('masthead').classList.toggle('scrolled',scrollY>24);}addEventListener('scroll',scrollMast,{passive:true});scrollMast();if(route==='archive'&&!saved){const club=query.get('club')||'manchester-city',competition=query.get('competition')||'all',evidence=query.get('evidence')||'detail';const feature=exhibitionPick(M.filter(m=>matchClub(m,club)&&matchComp(m,competition)&&hasEvidence(m,evidence,club)));if(feature)selected=feature.id}refresh();if(route==='archive'){const index=$('archiveIndex');if(!query.has('club')&&!query.has('evidence')&&!query.has('competition'))index.open=false;$('openArchive').onclick=()=>{index.open=true}}homeOverview();scopeSeason(activeTeam,false);if(route==="team"){document.querySelector('.club-cover h1').insertAdjacentHTML('afterbegin',badge(document.body.dataset.team,'crest-hero'));options("teamFilter",Object.keys(competitions),cp);teamPage();$("teamFilter").onchange=teamPage;}motion();if(route==='archive'&&saved)requestAnimationFrame(()=>$('match').scrollIntoView());

/* Closed mast reading edge. The fixed painted scenes, panel surfaces,
   canvas and shared mobile push-flow retain their own compositing. Only
   actual text/control/graphic atoms crossing the mast are separated. */
(()=>{
  'use strict';
  const body=document.body,mast=document.getElementById('masthead'),main=document.querySelector('main');
  if(!mast||!main||!window.CSS?.supports?.('clip-path','inset(1px)'))return;
  const foreground=[...main.children].filter(el=>el.matches('section,header,aside,p,footer'));
  const cuts=new Map(),measure=document.createElement('canvas').getContext('2d');
  let frame=0,focusFrame=0;
  const open=()=>body.classList.contains('poetic-menu-disclosed')||mast.hasAttribute('data-poetic-disclosure-open')||mast.querySelector('#menu-toggle[aria-expanded="true"]');
  const edge=()=>Math.max(0,mast.getBoundingClientRect().bottom);
  function paint(el,cut){
    if((cuts.get(el)||0)===cut)return;
    if(cut>0){el.setAttribute('data-matchday-reading-edge','');el.style.setProperty('--matchday-reading-cut',cut+'px');cuts.set(el,cut);}
    else{el.removeAttribute('data-matchday-reading-edge');el.style.removeProperty('--matchday-reading-cut');cuts.delete(el);}
  }
  function fit(){
    frame=0;const boundary=edge();
    if(open()||scrollY<=1||boundary<=0||boundary>innerHeight/2){for(const el of cuts.keys())paint(el,0);return}
    const active=document.activeElement,focus=active&&active!==body&&active.getBoundingClientRect();
    const protectFocus=focus&&active!==main&&!foreground.includes(active)&&focus.top<boundary&&focus.bottom>0;
    const modal=document.querySelector('dialog[open],[role="dialog"][aria-modal="true"]:not([hidden])');
    const popover=CSS.supports('selector(:popover-open)')&&document.querySelector(':popover-open');
    const next=new Map(),range=document.createRange();
    // The mast's actual lettering and icons do not occupy its blank bottom
    // padding. Avoid creating a clip layer merely because an unrelated
    // line-height box grazes that padding (which can change text shadows).
    const inkBoxes=[],visibleInkBoxes=[];
    for(const el of mast.querySelectorAll('.brand img,.brand span,#navigation a,.headtools svg,#language-label')){
      const r=el.getBoundingClientRect();
      if(r.height<=0||r.width<=0)continue;
      if(el.matches('img,svg')){
        inkBoxes.push(r);
        // The authored star logo is a 48-square viewBox whose painted paths
        // end at y=43. Allow one extra SVG unit, not the transparent padding.
        visibleInkBoxes.push(el.matches('.brand img')?{left:r.left,right:r.right,top:r.top,bottom:r.top+r.height*44/48}:r);
      }
      else{range.selectNodeContents(el);for(const box of range.getClientRects())if(box.width>0&&box.height>0){inkBoxes.push(box);visibleInkBoxes.push(box);}}
    }
    const inkEdge=Math.min(boundary,Math.max(0,...inkBoxes.map(box=>box.bottom))+3);
    const competes=(box,exact=false)=>(exact?visibleInkBoxes:inkBoxes).some(ink=>
      box.left<ink.right+(exact?0:6)&&box.right>ink.left-(exact?0:6)&&box.top<ink.bottom+(exact?0:3)&&box.bottom>ink.top-(exact?0:3));
    function numericInk(el,node,boxes){
      // A single-line number may have a font-ascent box much taller than
      // its actual painted digit glyph. Use measured ink only when this
      // font's metrics agree with the real Range; otherwise keep that Range.
      if(!measure||boxes.length!==1||!/^\d+(?:[.,]\d+)?$/.test(node.textContent))return null;
      const style=getComputedStyle(el),box=boxes[0];
      measure.font=[style.fontStyle,style.fontWeight,style.fontSize,style.fontFamily].join(' ');
      measure.textAlign='left';measure.textBaseline='alphabetic';
      if('letterSpacing' in measure)measure.letterSpacing=style.letterSpacing==='normal'?'0px':style.letterSpacing;
      const m=measure.measureText(node.textContent);
      if(!Number.isFinite(m.fontBoundingBoxAscent+m.fontBoundingBoxDescent+m.actualBoundingBoxAscent+m.actualBoundingBoxDescent)||
         Math.abs(m.fontBoundingBoxAscent+m.fontBoundingBoxDescent-box.height)>1)return null;
      const baseline=box.top+m.fontBoundingBoxAscent;
      // Numeric OpenType features can adjust advances independently of their
      // vertical ink. Retain the full layout width as a conservative union.
      return {left:Math.min(box.left,box.left-m.actualBoundingBoxLeft),right:Math.max(box.right,box.left+m.actualBoundingBoxRight),
        top:baseline-m.actualBoundingBoxAscent,bottom:baseline+m.actualBoundingBoxDescent};
    }
    function visit(el,knownRect){
      const r=knownRect||el.getBoundingClientRect();
      if(r.height<=0||r.bottom<=0||r.top>=boundary)return;
      if((protectFocus&&(el===active||active.contains(el)))||(modal&&(el===modal||modal.contains(el)))||
         (popover&&(el===popover||popover.contains(el))))return;
      // Descend panel wrappers, retaining their original gradients and
      // borders. Inline text, actual controls, badges and chart markers may
      // be clipped without introducing a continuous full-width seam.
      const graphic=el.matches('img,svg,input,select,textarea,progress,meter,video,canvas,i.dot');
      const text=[...el.childNodes].filter(node=>node.nodeType===3&&node.textContent.trim());
      // Fully withdrawn atoms with ample shadow clearance can leave the mast
      // clean as before. At the reading boundary itself, make a new clip
      // layer only for an actual two-dimensional ink collision. A wrapped
      // fixture name in the horizontal gap after Archive is not competing
      // with navigation; clipping it can rerasterize its lower text shadow.
      const entirelyWithin=r.bottom<=boundary-32;
      const crosses=(box,exact=false)=>box.bottom>0&&box.top<inkEdge&&(entirelyWithin||competes(box,exact));
      const textCrosses=text.some(node=>{
        range.selectNodeContents(node);
        const boxes=[...range.getClientRects()],ink=!entirelyWithin&&numericInk(el,node,boxes);
        return ink?crosses(ink,true):boxes.some(box=>crosses(box));
      });
      if((graphic&&crosses(r))||textCrosses){
        const focused=protectFocus&&el.contains(active),overlay=(modal&&el.contains(modal))||(popover&&el.contains(popover));
        if(!focused&&!overlay)next.set(el,Math.max(0,boundary-r.top));
        return;
      }
      if(graphic)return;
      // The archive's original single-column scrolling result list can
      // contain all 632 fixtures. Its row rectangles are ordered vertically;
      // locate the visible boundary in logarithmic reads, not 632 per frame.
      const children=el.children;
      if(el.id==='archiveResults'&&children.length>24&&children[0].matches('button.matchrow')&&
         children[children.length-1].matches('button.matchrow')&&getComputedStyle(el).display==='block'){
        let low=0,high=children.length;
        while(low<high){
          const mid=(low+high)>>1;
          if(children[mid].getBoundingClientRect().bottom<=0)low=mid+1;else high=mid;
        }
        for(let i=Math.max(0,low-1);i<children.length;i++){
          const child=children[i],box=child.getBoundingClientRect();
          if(box.top>=boundary)break;
          visit(child,box);
        }
        return;
      }
      // Section and calendar/rail wrappers themselves are never masked.
      for(const child of children)visit(child);
    }
    for(const el of foreground)visit(el);
    // Geometry reads are above; paint writes happen only for the changed
    // intersecting leaves, preserving every lower element and its layer.
    for(const el of cuts.keys())if(!next.has(el))paint(el,0);
    for(const [el,cut] of next)paint(el,cut);
  }
  function queue(){if(!frame)frame=requestAnimationFrame(fit)}
  main.addEventListener('focusin',e=>{
    const target=e.target;
    if(!foreground.some(el=>el!==target&&el.contains(target)))return;
    if(focusFrame)cancelAnimationFrame(focusFrame);
    focusFrame=requestAnimationFrame(()=>{
      focusFrame=0;if(open()||target!==document.activeElement)return;
      const r=target.getBoundingClientRect(),boundary=edge();
      if(r.bottom>0&&r.top<boundary+6&&boundary<innerHeight/2)
        scrollBy({top:r.top-boundary-8,behavior:'instant'});
      queue();
    });
    queue();
  });
  main.addEventListener('focusout',queue);
  main.addEventListener('toggle',queue,true);
  main.addEventListener('close',queue,true);
  addEventListener('scroll',queue,{passive:true});
  main.addEventListener('scroll',queue,{passive:true,capture:true});
  addEventListener('resize',queue,{passive:true});
  addEventListener('pageshow',queue);
  addEventListener('hashchange',queue);
  const observer=new MutationObserver(queue);
  observer.observe(mast,{attributes:true,subtree:true,attributeFilter:['data-poetic-disclosure-open','aria-expanded']});
  observer.observe(body,{attributes:true,attributeFilter:['class']});
  observer.observe(main,{childList:true,subtree:true,characterData:true});
  if('ResizeObserver' in window){const resize=new ResizeObserver(queue);resize.observe(mast);for(const el of foreground)resize.observe(el);}
  queue();
})();
