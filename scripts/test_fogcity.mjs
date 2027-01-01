import {test} from 'node:test';
import assert from 'node:assert/strict';
import G from '../harbor/city-game.js';
function strategy(seed=1840,style='care'){
 let s=G.initial(seed);
 while(s.status==='active'){
  const p=[],x=G.inspect(s),order=style==='industry'?['old-quay','beacon','grain','water','homes','outer-quay','upper-homes','works','rail','clinic']:['water','grain','homes','old-quay','beacon','clinic','outer-quay','upper-homes','garden'];
  if(s.coins>=65)for(const k of order){const site=G.sites.find(z=>z.id===k);if(site.era>G.era(s.turn)||s.levels[k]>=3)continue;if((k==='water'||k==='clinic')&&x.services<s.pop+9||k==='grain'&&x.food<s.pop+6||k.includes('homes')&&x.homes<s.pop+8||k.includes('quay')&&x.ships>=x.cap-2||k==='beacon'&&s.levels[k]<2||['works','rail','garden'].includes(k)&&s.coins>125){p.push(k);break}}
  s=G.step(s,p,1);
 }
 return s;
}
test('99 annual decisions, diverse feasible city layouts, dated ending and replay',()=>{
 const care=strategy(1840,'care'),industry=strategy(1840,'industry');
 for(const s of [care,industry]){assert.equal(s.turn,99);assert.equal(s.status,'complete');assert.equal(s.log[0].year,1840);assert.equal(s.log.at(-1).year,1938);assert.deepEqual(G.restore(G.persist(s)),s);assert.equal(G.step(s),null)}
 assert.equal(care.levels.works,0);assert.equal(care.levels.garden,3);assert.equal(industry.levels.works,3);assert.equal(industry.levels.garden,0);assert.notEqual(care.pop,industry.pop);assert.notEqual(care.coins,industry.coins);
 assert.equal(G.legacy(care).profile,'haven');assert.equal(G.legacy(industry).profile,'voyage');
});
test('over-taxing and neglect produces a failed charter',()=>{let s=G.initial(1840);while(s.status==='active')s=G.step(s,[],2);assert.equal(s.status,'abandoned');assert.equal(s.turn,25);assert.equal(s.mood,0)});
test('actual cost and capacity causal constraints and no mutation',()=>{
 const s=G.initial(1840),a=G.inspect(s),b=G.inspect(s,['old-quay','grain']);assert.equal(s.levels['old-quay'],1);assert.equal(b.cap,a.cap+14);assert.ok(Math.abs(b.food-(a.food+9+(b.ships-a.ships)*.34))<.11);assert.ok(b.spend>0);assert.ok(b.upkeep>a.upkeep);assert.equal(G.inspect(s,['rail']),null);assert.equal(G.inspect(s,['grain','grain']),null);assert.equal(G.inspect(s,['grain','water','clinic']),null);assert.equal(G.inspect({...s,coins:1},['grain']),null);assert.equal(G.inspect({...s,levels:{...s.levels,grain:3}},['grain']),null);
});
test('tax changes real traffic/income/morale tradeoff',()=>{const s=G.initial(1840),low=G.inspect(s,[],0),high=G.inspect(s,[],2);assert.ok(low.ships>=high.ships);assert.ok(high.revenue>low.revenue);assert.ok(low.feeling>high.feeling)});
test('multi-year passage pauses at era, risk, or completion and only builds once',()=>{
 let s=G.initial(1840);let a=G.advance(s,['grain'],1,5);assert.ok(a.state.turn>=1&&a.state.turn<=5);assert.equal(a.state.levels.grain,1);
 s={...s,turn:24,coins:1000,pop:20,mood:100};a=G.advance(s,[],1,5);assert.equal(a.reason,'era');assert.equal(a.state.turn,25);
 s={...G.initial(1840),coins:1,mood:9,pop:70};a=G.advance(s,[],2,5);assert.equal(a.state.turn,1);assert.ok(['crisis','abandoned','insolvent'].includes(a.reason));
});
test('deterministic events and era-specific event availability; invalid replay rejected',()=>{
 for(let i=0;i<99;i++){assert.deepEqual(G.event(1840,i),G.event(1840,i));assert.ok((G.event(1840,i).era||0)<=G.era(i))}
 assert.equal(G.restore({seed:1,actions:[{rate:1,plan:['rail']}]}),null);
 assert.equal(G.restore({seed:1,actions:[{rate:7,plan:[]}]}),null);
});
console.log(JSON.stringify(['care','industry'].map(style=>{const s=strategy(1840,style);return {style,turn:s.turn,pop:s.pop,mood:s.mood,coins:s.coins,legacy:G.legacy(s),levels:s.levels}})));
