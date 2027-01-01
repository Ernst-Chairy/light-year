/* Original fictional 99-year civic simulation. All money = thousand crowns;
   people and service capacity = thousand residents; annual values rounded. */
(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.FogCity=api})(globalThis,()=>{
'use strict';
const START=1840, YEARS=99, MAX_BUILD=2;
const eraNames=[['风帆与晨雾','Sails and mist'],['蒸汽与新航道','Steam and new routes'],['铁轨与高城','Rails and high terraces'],['电灯与百年港湾','Electric lights and legacy']];
const sites=[
 {id:'old-quay',type:'dock',name:['旧港泊位','Old quay'],x:40.8,y:63.7,cost:17,maint:1.5,era:0,desc:['每级增加 14 艘年泊位容量与港口就业。','Each level adds 14 annual berths and maritime jobs.']},
 {id:'outer-quay',type:'dock',name:['外海船坞','Outer berth'],x:42.5,y:79.2,cost:20,maint:1.5,era:1,desc:['每级增加 14 艘年泊位容量。蒸汽时代开放。','Each level adds 14 annual berths; opens in the steam era.']},
 {id:'grain',type:'grain',name:['谷仓台地','Granary terrace'],x:22.1,y:58.8,cost:14,maint:1,era:0,desc:['每级储粮满足 9 千人，并减轻歉收。','Each level supplies 9k food capacity and cushions poor harvests.']},
 {id:'water',type:'water',name:['山泉水网','Spring waterworks'],x:20.5,y:44.4,cost:15,maint:1.4,era:0,desc:['每级增加 12 千人的清洁水供应，抵御疫病。','Each level serves 12k people with clean water and limits outbreaks.']},
 {id:'homes',type:'home',name:['西岸民居','West-bank homes'],x:20.5,y:83,cost:15,maint:1.1,era:0,desc:['每级增加 12 千人的居住空间。','Each level houses 12k additional residents.']},
 {id:'upper-homes',type:'home',name:['上城台地','Upper terraces'],x:17.5,y:31.5,cost:19,maint:1.2,era:1,desc:['每级增加 12 千人的居住空间。','Each level houses 12k additional residents.']},
 {id:'clinic',type:'clinic',name:['临海医馆','Harbor infirmary'],x:12.5,y:57,cost:16,maint:1.3,era:0,desc:['每级服务 7 千人，减缓疾病与公共卫生压力。','Each level supports 7k residents and reduces epidemic losses.']},
 {id:'works',type:'industry',name:['蒸汽工坊','Steam workshops'],x:32.7,y:54.2,cost:23,maint:2,era:1,desc:['每级创造 5 千岗位及工业收入，增加污染压力。','Each level creates 5k jobs and industrial income, but adds pollution.']},
 {id:'rail',type:'rail',name:['崖顶铁路','Cliff railway'],x:36.5,y:37.8,cost:26,maint:2,era:2,desc:['每级增加陆路贸易供给、就业与粮食输入。','Each level expands overland trade, jobs and food imports.']},
 {id:'beacon',type:'beacon',name:['潮汐钟塔灯网','Tidal clock lights'],x:65.2,y:50.5,cost:17,maint:1.4,era:0,desc:['每级减轻航雾损失，增强航运韧性。','Each level protects trade against fog and strengthens navigation.']},
 {id:'garden',type:'garden',name:['灯火花园','Lantern gardens'],x:25.3,y:18.5,cost:18,maint:1.25,era:2,desc:['每级增加公共绿地与民心，缓和工业代价。','Each level adds public space and morale, offsetting industrial costs.']}
];
const taxes=[{name:['轻税','Light duty'],factor:.82,traffic:7,mood:1.1},{name:['均衡','Balanced'],factor:1,traffic:0,mood:0},{name:['重税','Heavy duty'],factor:1.23,traffic:-8,mood:-1.5}];
const eventList=[
 {id:'calm',name:['晴朗海路','Clear routes'],text:['商船按时抵港。','Merchant ships arrive on schedule.'],traffic:0,food:0,mood:0,fog:0,disease:0},
 {id:'fog',name:['浓雾封航','Dense fog'],text:['钟塔灯光与领航能力决定损失。','Clocktower lights and pilotage determine losses.'],traffic:0,food:0,mood:-.6,fog:11,disease:0},
 {id:'harvest',name:['丰收粮船','Harvest convoy'],text:['外海粮船补充仓储。','Grain convoys replenish stores.'],traffic:3,food:6,mood:.7,fog:0,disease:0},
 {id:'storm',name:['暴风潮汐','Storm surge'],text:['船坞吞吐受阻，补给减少。','Berth capacity is disrupted and supplies tighten.'],traffic:-3,food:-4,mood:-1,fog:9,disease:0},
 {id:'drought',name:['山谷歉收','Valley crop failure'],text:['谷仓储备能缓和粮价压力。','Granaries cushion pressure on supplies.'],traffic:0,food:-10,mood:-.8,fog:0,disease:0},
 {id:'epidemic',name:['疫病警报','Public-health alert'],text:['水网和医馆能有效防护。','Waterworks and clinics provide protection.'],traffic:-2,food:0,mood:-.5,fog:0,disease:9},
 {id:'boom',name:['商贸繁荣','Trade boom'],text:['更多货船寻求泊位。','More cargo vessels seek berths.'],traffic:10,food:2,mood:1,fog:0,disease:0},
 {id:'slump',name:['贸易萧条','Trade slump'],text:['船队减少，税收承压。','Fewer ships put pressure on receipts.'],traffic:-9,food:-2,mood:-.5,fog:0,disease:0},
 {id:'steam',name:['蒸汽航商来访','Steamship merchants'],text:['新式货轮为港口带来更多航运需求。','New steam cargo vessels seek the harbor.'],traffic:13,food:1,mood:0,fog:0,disease:0,era:1},
 {id:'railway',name:['高地商路开通','Highland railway trade'],text:['新铁路带来山谷粮食和商货。','Rail links bring grain and inland cargo.'],traffic:6,food:5,mood:.5,fog:0,disease:0,era:2},
 {id:'lights',name:['万家电灯','City of electric lights'],text:['灯火贯穿全城，新的夜间商贸蓬勃发展。','Electric light opens a new era of night commerce.'],traffic:7,food:0,mood:1.4,fog:2,disease:0,era:3}
];
const clamp=(v,min,max)=>Math.max(min,Math.min(max,v));const q=v=>Math.round(v*10)/10;
const era=turn=>Math.min(3,Math.floor(turn/25));
function event(seed,turn){
 if(turn===0)return eventList[0];let n=(seed+Math.imul(turn+1,2654435761))>>>0;n^=n>>>16;n=Math.imul(n,2246822519)>>>0;n^=n>>>13;n=Math.imul(n,3266489917)>>>0;n^=n>>>16;
 const deck=eventList.filter(e=>(e.era||0)<=era(turn));return deck[(n>>>0)%deck.length];
}
function initial(seed=1840){
 const levels=Object.fromEntries(sites.map(s=>[s.id,0]));levels['old-quay']=1;
 return {seed:seed>>>0,turn:0,coins:62,pop:20,mood:64,levels,rate:1,log:[],status:'active',peak:20};
}
function totals(levels){const out={};for(const s of sites)out[s.type]=(out[s.type]||0)+levels[s.id];return out}
function cost(state,id,levels=state.levels){
 const s=sites.find(x=>x.id===id);if(!s)return Infinity;
 return Math.round(s.cost*(1+.48*levels[id])*(1+.10*era(state.turn)));
}
function validatePlan(state,plan){
 if(state.status!=='active'||!Array.isArray(plan)||plan.length>MAX_BUILD||new Set(plan).size!==plan.length)return null;
 const lv={...state.levels};let spend=0;
 for(const id of plan){const s=sites.find(x=>x.id===id);if(!s||s.era>era(state.turn)||lv[id]>=3)return null;spend+=cost(state,id,lv);lv[id]++;}
 if(spend>state.coins)return null;return {lv,spend};
}
function inspect(state,plan=[],rate=state.rate){
 const p=validatePlan(state,plan);if(!p||!taxes[rate])return null;
 const a=totals(p.lv), e=event(state.seed,state.turn), tx=taxes[rate], phase=era(state.turn), pop=state.pop;
 const beacon=a.beacon,grain=a.grain,water=a.water,clinic=a.clinic,rail=a.rail,industry=a.industry,garden=a.garden;
 const cap=18+14*a.dock, demand=Math.max(0,24+pop*.50+phase*9+rail*5+tx.traffic+e.traffic-Math.max(0,e.fog-beacon*4));
 const ships=Math.floor(Math.min(cap,demand)), food=q(15+ships*.34+grain*9+rail*3+e.food+(e.food<0?Math.min(-e.food,grain*2):0));
 const homes=25+a.home*12, services=22+water*12+clinic*7, jobs=q(12+ships*.55+industry*5+rail*3);
 const foodGap=q(Math.max(0,pop-food)),houseGap=q(Math.max(0,pop-homes)),serviceGap=q(Math.max(0,pop-services)), jobGap=q(Math.max(0,pop-jobs));
 const revenue=q(ships*.93*tx.factor+pop*.34+industry*4.5+rail*2.8);
 const upkeep=q(6+pop*.58+sites.reduce((sum,s)=>sum+s.maint*p.lv[s.id],0)+phase*2);
 const coins=q(state.coins-p.spend+revenue-upkeep);
 const disease=Math.max(0,e.disease-water*3-clinic*3);
 const feeling=q(.7+tx.mood+Math.min(2.1,water*.45+clinic*.45+garden*.55)+e.mood-disease*.6-foodGap*.85-houseGap*.38-serviceGap*.35-jobGap*.20-industry*.35);
 const mood=q(clamp(state.mood+feeling,0,100));
 let growth=0;
 if(mood>=54&&foodGap===0&&houseGap===0&&serviceGap<=1&&jobGap<=2)growth=.5+Math.min(1.3,Math.max(0,(jobs-pop)/10))+Math.max(0,(mood-60)/65);
 else if(mood<35||foodGap>=3||serviceGap>=5)growth=-.6-Math.min(1.5,foodGap/9+serviceGap/14);
 else if(mood>=44&&foodGap===0&&houseGap===0)growth=.22;
 const nextPop=q(clamp(pop+growth,1,130));
 return {year:START+state.turn,era:phase,event:e.id,rate,plan:[...plan],levels:p.lv,spend:p.spend,cap,ships,food,homes,services,jobs,foodGap,houseGap,serviceGap,jobGap,disease,revenue,upkeep,coins,mood,feeling,pop:nextPop,growth:q(nextPop-pop),net:q(revenue-upkeep),crisis:coins<12||mood<37||foodGap>=3||serviceGap>=5||disease>=6};
}
function step(state,plan=[],rate=state.rate){
 const x=inspect(state,plan,rate);if(!x)return null;
 const turn=state.turn+1,status=x.coins<0?'insolvent':x.mood<=0?'abandoned':turn>=YEARS?'complete':'active';
 return {...state,turn,coins:x.coins,pop:x.pop,mood:x.mood,levels:x.levels,rate,status,peak:Math.max(state.peak,x.pop),log:[...state.log,x]};
}
function advance(state,plan=[],rate=state.rate,count=1){
 if(!Number.isInteger(count)||count<1||count>5)return null;
 let current=state,reason='requested';
 for(let i=0;i<count;i++){
   const n=step(current,i===0?plan:[],rate);if(!n)return i?{state:current,reason:'closed'}:null;
   current=n;
   if(n.status!=='active'){reason=n.status;break}
   if(era(n.turn)!==era(n.turn-1)){reason='era';break}
   if(n.log.at(-1).crisis){reason='crisis';break}
 }
 return {state:current,reason};
}
function restore(raw){
 if(!raw||!Number.isInteger(raw.seed)||raw.seed<0||raw.seed>4294967295||!Array.isArray(raw.actions)||raw.actions.length>YEARS)return null;
 let s=initial(raw.seed);
 for(const i of raw.actions){if(!Number.isInteger(i.rate))return null;s=step(s,i.plan,i.rate);if(!s)return null}
 return s;
}
function persist(state){return {seed:state.seed,actions:state.log.map(x=>({plan:x.plan,rate:x.rate}))}}
function legacy(s){
 const a=totals(s.levels),ports=a.dock+a.beacon,care=a.water+a.clinic+a.garden;
 let profile=ports>=care&&ports>=a.industry+a.rail?'voyage':care>=a.industry+a.rail?'haven':'industry';
 return {profile,built:Object.values(s.levels).reduce((x,y)=>x+y,0)-1,ships:s.log.reduce((x,y)=>x+y.ships,0),revenue:q(s.log.reduce((x,y)=>x+y.revenue,0)),crises:s.log.filter(x=>x.crisis).length,peak:s.peak};
}
return {START,YEARS,MAX_BUILD,era,eraNames,sites,eventList,taxes,event,initial,totals,cost,validatePlan,inspect,step,advance,restore,persist,legacy};
});
