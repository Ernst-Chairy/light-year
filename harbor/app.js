(() => {
  const {$,t,save,read,stamp}=LY;
  const G=Harbor, key='harbor.v1';
  const outcomes={
    bankrupt:['破产的港务局','Insolvent','国库已经见底。下次试着留一年的维护费，再动工。','The treasury ran dry. Try keeping a year of upkeep in reserve before building.'],
    revolt:['沉默的码头','The silent docks','工人离开了码头。试试减税和提前囤粮，给港城一点喘息的余地。','The dockworkers walked out. Lower duties and early food reserves may help the next council.'],
    prosper:['灯火长明','A harbor of lights','码头通宵灯火不息。粮食、工作和结余让这座港城熬过了十二年风浪。','Lamplight fills the quays. Food, jobs and a surplus have carried this city through twelve years.'],
    crowded:['涌动的港湾','A restless port','港城吸引了新居民。下一局，试试把更多收入留给民生与储备。','New residents have filled the harbor. Next time, leave a little more for public works and reserves.'],
    quiet:['宁静的海岬','The quiet cape','城市延续了下来，人口却没能达到目标。试试早些扩建泊位，给新居民预留粮食。','The city endured but grew too slowly. Try adding berths earlier and setting aside food for new arrivals.']
  };
  let s=G.restore(read(key,null))||G.start(), action=3, rate=1;
  const signed=n=>n>0?'+'+n:String(n);
  const sign=n=>n>0?'up':n<0?'down':'same';
  const works=G.projects.map((p,i)=>make('.works',()=>{action=i;preview();}));
  const duties=G.taxes.map((p,i)=>make('.rates',()=>{rate=i;preview();}));
  function make(selector,fn){
    const b=document.createElement('button');
    b.onclick=fn;
    $(selector).append(b);
    return b;
  }
  function preview(){
    const next=G.advance(s,action,rate);
    if(!next)return;
    const f=next.log.at(-1);
    const tax=G.taxes[rate];
    works.forEach((b,i)=>{
      const [zh,en,cost,a,d,k]=G.projects[i];
      b.disabled=cost>s.coins;
      b.setAttribute('aria-pressed',action===i);
      b.innerHTML='<b>'+t(zh,en)+' <em>'+(cost?'−'+cost:'0')+'</em></b><span>'+t(a,d)+'</span>'+
        (cost?'<span>'+t('现有 ','Built ')+s[k]+(b.disabled?t(' · 余额不足',' · Unaffordable'):'')+'</span>':'');
    });
    duties.forEach((b,i)=>{
      b.setAttribute('aria-pressed',rate===i);
      b.textContent=t(...G.taxes[i]);
    });
    $('#rateNote').textContent=t('船只 ','Arrivals ')+signed(tax[2])+t(' · 每船收入 ',' · Duty per ship ')+tax[3]+t(' · 民心 ',' · Morale ')+signed(tax[4]);
    const line=(a,b)=>'<div class="split"><span>'+a+'</span><b>'+b+'</b></div>';
    const changes=[['coins','国库','Treasury'],['people','人口','People'],['mood','民心','Morale']];
    $('#prediction').innerHTML=
      line(t('预计到港','Arrivals'),f.ships+t(' 艘 · ',' · ')+(f.jobs?t('岗位充足','Jobs plentiful'):t('就业不足','Too few jobs')))+
      line(t('粮食可供','Food capacity'),f.food+t(' 千人 · ','k · ')+(f.deficit?t('短缺 ','Short by ')+f.deficit+t(' 千人','k'):t('充足','Enough')))+
      line(t('收入 − 维护 − 建设','Income − upkeep − works'),f.receipts+' − '+f.upkeep+' − '+f.cost)+
      '<p>'+changes.map(([k,z,e])=>t(z,e)+' <span data-sign="'+sign(next[k]-s[k])+'">'+signed(next[k]-s[k])+(k==='people'?t(' 千','k'):'')+'</span>').join('　')+'</p>'+
      (next.coins<0||next.mood<=0?'<p>'+t('警告：此决策会让本局提前结束。','Warning! This decision ends your game.')+'</p>':'');
    $('#advance').textContent=t('结束 '+(1840+s.log.length)+' 年','End '+(1840+s.log.length))+' →';
  }
  function render(){
    const n=s.log.length, end=G.ending(s);
    $('#year').textContent=(1840+n-(end?1:0))+t(' 年   ·   ','    /    ')+(end?t('终章','EPILOGUE'):t('第 '+(n+1)+' / 12 年','YEAR '+(n+1)+' OF 12'));
    $('#timeline').innerHTML=Array.from({length:G.years},(_,i)=>'<span class="'+(i<n?'passed':i===n&&!end?'active':'')+'"></span>').join('');
    for(const k of ['coins','people','mood']){
      const before=s.log[n-2]||{coins:34,people:20,mood:62};
      const delta=s[k]-before[k];
      $('#'+k).textContent=s[k]+(k==='people'?t(' 千','k'):'');
      $('#'+k+'D').textContent=n?signed(delta):'';
      $('#'+k+'D').dataset.sign=sign(delta);
    }
    $('#table').hidden=!!end;
    $('#result').hidden=!end;
    if(end){
      const [a,b,c,d]=outcomes[end];
      $('#result h2').textContent=t(a,b);
      $('#result p').textContent=t(c,d);
      $('#result a').href='/postcards/?scene=harbor&date='+(1839+n)+'-12-31';
    }else{
      const [a,b,c,d]=G.seasons[s.events[n]];
      $('#event').textContent=t(a,b);
      $('#news').textContent=t(c,d);
      preview();
    }
    $('#history').innerHTML=s.log.map((year,i)=>{
      const p=t(...G.projects[year.action]), rateName=t(...G.taxes[year.rate]);
      const summary=(1840+i)+' · '+t(...G.seasons[year.event])+' · '+p+' · '+rateName;
      const body=t('国库 ','Treasury ')+year.coins+t('，人口 ',', population ')+year.people+t(' 千，民心 ','k, morale ')+year.mood+
        t('。到港船只 ','. Ships ')+year.ships+t('，收入 ',', receipts ')+year.receipts+t('，维护 ',', upkeep ')+year.upkeep+t('，建设 ',', works ')+year.cost+t('。','.');
      return '<details'+(i===n-1?' open':'')+'><summary>'+summary+'</summary><p>'+body+'</p></details>';
    }).reverse().join('')||t('第一年结束后，这里会记下你的选择。','Your first decisions will appear here at year end.');
  }
  function top(){document.querySelector('.port-scene').scrollIntoView({block:'start',behavior:'instant'});}
  $('#advance').onclick=()=>{
    const next=G.advance(s,action,rate);
    if(!next)return;
    s=next;
    save(key,s);
    if(s.log.length>=3)stamp('harbor');
    action=3;
    render();
    if(G.ending(s))$('#result').focus({preventScroll:true});
    top();
  };
  $('#reset').onclick=()=>{ $('#confirm').returnValue=''; $('#confirm').showModal(); };
  $('#confirm').onclose=()=>{
    if($('#confirm').returnValue!=='yes')return;
    s=G.start();action=3;rate=1;
    save(key,s);render();top();
  };
  document.addEventListener('lylanguage',render);
  render();
})();
