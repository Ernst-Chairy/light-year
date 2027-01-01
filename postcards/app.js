(() => {
  'use strict';
  const {$,t,stamp,count,notify}=LY;
  const O=Orbit, params=new URLSearchParams(location.search);
  const scenes=[
    ['postcards','黄昏邮筒','Blue hour'],
    ['orrery','冰环之外','Beyond the rings'],
    ['harbor','夜港灯火','Harbour lights'],
    ['light-year','暮色海峡','The twilight strait'],
    ['observatory','云端观测庭','The cloud observatory']
  ];
  const lines=[
    ['希望有一天，我也能像光一样走得那么远。','I hope one day I can travel as far as light.'],
    ['今天经过海边，风把一封没写完的信翻到了背面。','On the shore today, the wind turned the page of a letter I hadn’t finished.'],
    ['等这道光到你那里，窗台上的茶应该刚好能喝了。','By the time this light reaches you, the tea on my windowsill may be cool.'],
    ['我把傍晚的海装进信封，留了一点地方给星星。','I folded the evening sea into an envelope and left room for the stars.'],
    ['你那里的日落，是什么颜色？','What color is the sunset where you are?']
  ];
  const canvas=$('#letter'), c=canvas.getContext('2d');
  const dest=$('#to'), date=$('#date'), message=$('#message'), from=$('#from');
  const eligible=scene=>scene[0]!=='observatory'||count()===3;
  // Keep historical scene query keys; every artwork except the approved mailbox
  // is an independent postcard-only asset, never a live website cover.
  const path=([k])=>k==='postcards'?'/lab/art/postcards.webp':'/postcards/art/'+k+'.webp';
  let scene=scenes.find(s=>s[0]===params.get('scene')&&eligible(s))||scenes[0];
  let sealed=false, preset=0, image, request, failed=false;
  const toName=i=>i==='sun'?['太阳','Sun']:O.names[Number(i)];
  for(const value of ['sun','0','1','3','4','5','6','7']){
    dest.add(new Option('',value));
  }
  dest.value=[...dest.options].some(o=>o.value===params.get('planet'))?params.get('planet'):'3';
  const today=O.date(Math.min(O.max,Math.max(O.min,Date.now())));
  let validDay=Number.isFinite(O.parse(params.get('date')))?params.get('date'):today;
  date.value=validDay;

  function chooseArt(){
    $('#sceneName').textContent=t(...scene.slice(1));
    $('#scenes').replaceChildren(...scenes.map(s=>{
      const b=document.createElement('button');
      const locked=!eligible(s);
      b.title=locked?t('集齐三枚护照印章解锁云端观测庭','Collect all three stamps for the cloud observatory'):t(...s.slice(1));
      b.setAttribute('aria-label',b.title);
      b.setAttribute('aria-pressed',scene===s);
      if(locked){
        b.setAttribute('aria-disabled','true');
        b.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="10" width="14" height="11" rx="2"/><path d="M8 10V6a4 4 0 018 0v4M12 15v2"/></svg>';
        b.onclick=()=>$('[data-passport]').click();
      }else{
        b.style.backgroundImage='url('+path(s)+')';
        b.onclick=()=>{
          if(scene===s)return;
          scene=s;sealed=false;chooseArt();loadArt();
          $('#scenes [aria-pressed=true]').focus({preventScroll:true});
        };
      }
      return b;
    }));
  }
  function loadArt(){
    image=null;failed=false;
    const next=new Image();
    request=next;
    next.onload=()=>{if(next===request){image=next;draw();}};
    next.onerror=()=>{if(next===request){failed=true;draw();}};
    next.src=path(scene);
    draw();
  }
  function line(x,y,x2,y2){
    c.beginPath();c.moveTo(x,y);c.lineTo(x2,y2);c.stroke();
  }
  function seal(target){
    c.save();
    c.translate(1270,817);
    c.rotate(-.22);
    c.strokeStyle=c.fillStyle=sealed?'#ab4132':'#c2ae90';
    c.lineWidth=sealed?5:2;
    const ring=r=>{c.beginPath();c.arc(0,0,r,0,Math.PI*2);c.stroke();};
    if(!sealed) c.setLineDash([9,9]);
    ring(132);
    c.textAlign='center';
    if(sealed){
      c.lineWidth=2;ring(121);
      c.font='bold 23px Georgia,serif'; c.fillText('LIGHT-YEAR',0,-68);
      c.font='bold 31px Georgia,serif'; c.fillText(target.toUpperCase(),0,-17,209);
      c.lineWidth=3;line(-109,0,109,0);line(-101,56,101,56);
      c.font='600 26px monospace'; c.fillText(validDay.replaceAll('-','.'),0,38);
      c.font='25px serif'; c.fillText('✦   ✧   ✦',0,95);
      for(let i=0;i<3;i++){
        const y=14*i;
        c.beginPath();c.moveTo(128,y);
        c.bezierCurveTo(171,y-17,176,y+17,226,y); c.stroke();
      }
    }else{
      c.font='29px Georgia,serif'; c.fillText('✧',0,-18);c.fillText('POSTAGE',0,28);
    }
    c.restore();
  }
  // Reflow at word boundaries, falling back to graphemes for long tokens.
  const segmenter=typeof Intl.Segmenter==='function'?new Intl.Segmenter(undefined,{granularity:'grapheme'}):null;
  function wrap(raw,size){
    c.font='500 '+size+'px system-ui,sans-serif';
    const lines=[];
    const maxWidth=raw.length>20&&raw.length<=37&&/^[一-龥，。？！、]+$/.test(raw)?Math.min(962,Math.ceil(raw.length/2)*size):962;
    for(const paragraph of raw.replace(/\s*\n\s*/g,'\n').split('\n')){
      let row='';
      for(const token of paragraph.match(/[a-zA-Z0-9'’]+|[^a-zA-Z0-9'’]+/gu)||[]){
        if(/^[a-zA-Z0-9]/.test(token)&&c.measureText(token).width<=maxWidth&&c.measureText(row+token).width>maxWidth){
          lines.push(row.trimEnd());row='';
        }
        const chunks=segmenter?Array.from(segmenter.segment(token),a=>a.segment):Array.from(token);
        for(const ch of chunks){
          if(c.measureText(row+ch).width>maxWidth&&row){lines.push(row.trimEnd());row='';}
          if(row||ch.trim())row+=ch;
        }
      }
      lines.push(row.trimEnd());
    }
    return lines;
  }
  function draw(){
    const target=toName(dest.value);
    const ms=O.parse(validDay);
    const au=O.distance(O.elements(2,ms).xyz,dest.value==='sun'?undefined:O.elements(Number(dest.value),ms).xyz);
    const secs=Math.round(O.lightTime(au));
    const travel=Math.floor(secs/60)+t(' 分 ',' min ')+secs%60+t(' 秒',' s');
    $('#counter').textContent=message.value.length;
    $('#duration').textContent=t('单程光行时约 ','Light time ≈ ')+travel+' · '+au.toFixed(3)+' AU';
    $('#orbitLink').href='/orrery/?planet='+(dest.value==='sun'?'2':dest.value)+'&date='+validDay;
    $('#download').disabled=!sealed||!image;
    $('#quickSave').hidden=!sealed||!image;
    $('#seal').textContent=sealed?t('取下邮戳','Unstamp'):t('盖上邮戳','Stamp card');
    $('#seal').disabled=!image;
    $('#hint').textContent=failed?t('卡面载入失败，请刷新页面。','Could not load the artwork. Refresh to retry.'):sealed?t('已盖章 · 可以下载 PNG 了。','Stamped · Ready to download.'):'';
    c.fillStyle='#f9f1df'; c.fillRect(0,0,1500,1120);
    if(image){
      const {naturalWidth:w,naturalHeight:h}=image;
      const scale=Math.max(1444/w,594/h);
      const sw=1444/scale,sh=594/scale;
      c.drawImage(image,(w-sw)*.5,(h-sh)*.48,sw,sh,28,28,1444,594);
    }
    c.textAlign='left';
    c.fillStyle='#92483a';c.font='bold 32px system-ui,sans-serif';
    c.fillText(t('地球','EARTH')+'   →   '+t(target[0],target[1].toUpperCase()),68,698,590);
    c.font='25px monospace';c.fillStyle='#705e4e';c.textAlign='right';c.fillText(validDay+'   ·   12:00 UTC',1030,695);
    c.textAlign='left';
    const text=message.value.trim();
    let size=47,rows;
    const body=text.split(/\n/).length>4?text.replace(/\s+/g,' '):text;
    do{rows=wrap(body,size);if(rows.length*size*1.4<=256)break;size-=1;}while(size>18);
    const leading=Math.min(74,260/rows.length);
    c.strokeStyle='#d9cdb5'; c.lineWidth=2;
    c.fillStyle='#213754';
    rows.forEach((row,i)=>{
      const y=750+size*.72+leading*i;
      line(68,y+14,1030,y+14); c.fillText(row,68,y,962);
    });
    c.strokeStyle='#d6c6aa';line(1085,666,1085,1050);
    c.font='500 30px system-ui,sans-serif';c.fillStyle='#36465a';
    if(from.value.trim())c.fillText('—  '+from.value.trim(),68,1047,930);
    c.textAlign='center';c.font='28px Georgia, serif';c.fillStyle='#735039';
    c.fillText('Light-year Space',1270,1012);
    c.font='23px system-ui,sans-serif'; c.fillText('≈ '+travel,1270,1051,315);
    seal(target[1]);
  }
  function edit(){sealed=false;draw();}
  function language(){
    for(const o of dest.options)o.textContent=t(...toName(o.value));
    if(preset>=0)message.value=t(...lines[preset]);
    chooseArt();draw();
  }
  dest.onchange=edit;
  date.onchange=()=>{
    if(Number.isFinite(O.parse(date.value))){validDay=date.value;edit();}
  };
  date.onblur=()=>{
    if(Number.isFinite(O.parse(date.value)))return;
    date.value=validDay;
    notify(t('日期范围为 1800 至 2050 年。','Choose a date from 1800 through 2050.'));
  };
  message.oninput=()=>{preset=-1;edit();};
  from.oninput=edit;
  $('#inspire').onclick=()=>{
    preset=(preset+1)%lines.length;
    message.value=t(...lines[preset]);edit();
  };
  $('#seal').onclick=()=>{
    sealed=!sealed;
    if(sealed)stamp('postcards');
    draw();
    if(sealed&&innerWidth<=890)$('.studio').scrollIntoView({block:'start',behavior:'instant'});
  };
  $('#download').onclick=()=>{
    const filename='light-year-'+toName(dest.value)[1].toLowerCase()+'-'+validDay+'.png';
    canvas.toBlob(blob=>{
      if(!blob){notify(t('暂时无法导出，请重试。','Could not save. Please retry.'));return;}
      const a=document.createElement('a');
      a.href=URL.createObjectURL(blob);
      a.download=filename;
      document.body.append(a);a.click();a.remove();
      setTimeout(()=>URL.revokeObjectURL(a.href),60000);
    },'image/png');
  };
  $('#quickSave').onclick=()=>$('#download').click();
  document.addEventListener('lylanguage',language);
  document.addEventListener('passportchange',chooseArt);
  addEventListener('pageshow',event=>{if(event.persisted)chooseArt();});
  language();loadArt();
})();
