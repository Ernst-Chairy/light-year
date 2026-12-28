(() => {
  // A fictional economy. Money in thousands of crowns, population in thousands.
  const seasons = [
    // Title, description, ship arrivals, provisions, morale
    ['海面平静','Calm seas','航道畅通，船队按期进港。','The fleet keeps to its timetable.',0,0,0],
    ['商船改道','New trade route','南方的船队改在雾港补给。','Southern traders now resupply here.',5,0,0],
    ['夏季旱灾','Summer drought','河谷歉收，面粉价格上涨。','A poor valley harvest drives up flour prices.',0,-5,-2],
    ['海峡大雾','Channel fog','领航员封闭了外航道。','Pilots close the outer channel.',-5,0,0],
    ['丰收节','Harvest festival','谷仓满了，集市持续了三天。','Full granaries bring a three-day fair.',0,5,3],
    ['霍乱警报','Cholera alert','城里的医生在征集干净水源。','City doctors call for clean drinking water.',-1,0,-8],
    ['蒸汽船抵港','Steamship calls','新船队带来订单，也带来煤烟。','New orders arrive with clouds of soot.',6,0,-3],
    ['冬季风暴','Winter storm','沉船堵住航道，几处仓房进水。','A wreck blocks the channel. Warehouses flood.',-4,-3,-3],
    ['粮船来航','Grain convoy','远洋船队带来了廉价小麦。','A convoy brings affordable wheat.',3,3,1]
  ];
  const projects = [
    ['加建泊位','Build a berth',14,'每年多接待 4 艘船','4 more ships each year','docks'],
    ['扩充粮仓','Expand granaries',11,'每年多供应 4 千人','Feed 4k more people each year','stores'],
    ['铺设水管','Install water mains',10,'每年民心 +1，减轻疫病','+1 morale per year, milder outbreaks','water'],
    ['暂缓建设','Hold funds',0,'保留资金应对下一年','Save for next year','hold']
  ];
  const taxes = [
    ['低关税','Low',4,.69,3],['常规关税','Standard',0,1.02,0],['高关税','High',-4,1.46,-4]
  ];
  const years=12;
  function start(random=Math.random){
    const events=[0];
    for(let cycle=0;cycle<2;cycle++){
      const deck=[1,2,3,4,5,6,7,8];
      while(deck.length&&events.length<years)events.push(deck.splice(Math.floor(random()*deck.length),1)[0]);
    }
    return {events,coins:34,people:20,mood:62,docks:1,stores:1,water:0,log:[]};
  }
  function ending(s) {
    if(s.coins<0)return 'bankrupt';
    if(s.mood<=0)return 'revolt';
    if(s.log.length<years)return '';
    if(s.people>=30&&s.mood>=60&&s.coins>=15)return 'prosper';
    if(s.people>=30)return 'crowded';
    return 'quiet';
  }
  function advance(s,action,rate) {
    const event=s.events[s.log.length];
    if(ending(s)||!projects[action]||!taxes[rate])return null;
    const [,,cost,,,key]=projects[action];
    if(cost>s.coins)return null;
    const next={...s};
    if(cost)next[key]++;
    const [,,,,traffic,grain,feeling]=seasons[event];
    const [,,extra,duty,support]=taxes[rate];
    const ships=Math.max(0,8+next.docks*4+Math.floor(s.people/5)+traffic+extra);
    const receipts=Math.round(ships*duty+s.people*.19);
    const upkeep=Math.round(s.people*.55)+next.docks+next.stores+next.water*2;
    next.coins+=receipts-upkeep-cost;
    const food=16+4*next.stores+Math.floor(ships/4)+grain;
    const deficit=Math.max(0,s.people-food);
    const jobs=ships>=s.people*.72;
    const disease=event===5?Math.min(8,next.water*4):0;
    const moodChange=(jobs?1:-2)+support+next.water+feeling+disease-3*deficit;
    next.mood=Math.max(0,Math.min(100,s.mood+moodChange));
    const growth=next.mood<35||deficit>=4?-1:next.mood>=52&&deficit===0?1:0;
    const newcomers=growth===1&&ships>=s.people+3&&next.mood>=66?1:0;
    next.people+=growth+newcomers;
    next.log=[...s.log,{event,action,rate,cost,upkeep,receipts,ships,food,deficit,jobs,
      coins:next.coins,people:next.people,mood:next.mood}];
    return next;
  }
  // Replay only valid decisions when restoring a save, never trust cached totals.
  function restore(raw) {
    if(!Array.isArray(raw?.events)||raw.events.length!==years||
      !raw.events.every(n=>Number.isInteger(n)&&seasons[n])||
      !Array.isArray(raw.log)||raw.log.length>years)return null;
    let s={...start(),events:raw.events};
    for(const turn of raw.log){
      if(!Number.isInteger(turn?.action)||!Number.isInteger(turn?.rate))return null;
      s=advance(s,turn.action,turn.rate);
      if(!s)return null;
    }
    return s;
  }
  window.Harbor={start,advance,ending,restore,years,seasons,projects,taxes};
})();
