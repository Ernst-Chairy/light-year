/* The homepage instrument is an illustration, not a new ephemeris. */
(() => {
  'use strict';
  const slider = document.querySelector('#orbit-time');
  const output = document.querySelector('#orbit-day');
  const play = document.querySelector('#orbit-play');
  const playText = document.querySelector('#orbit-play-text');
  const dots = [...document.querySelectorAll('[data-orbit-point]')];
  const radii = [[18,10],[29,16],[42,23],[56,31],[78,43],[101,56],[126,69],[151,83]];
  const periods = [87.97,224.7,365.25,686.98,4332.59,10759,30688.5,60182];
  const phases = [.71,2.24,3.9,5.22,1.26,4.5,2.78,5.82];
  const key = 'light-year.home.orbit-offset-v1';
  if (slider && output && dots.length === 8) {
    try {
      const saved = localStorage.getItem(key);
      if (saved !== null && /^-?\d+$/.test(saved))
        slider.value = String(Math.max(-180,Math.min(180,Number(saved))));
    } catch {}
    const render = () => {
      const day = Number(slider.value);
      dots.forEach((dot,i) => {
        const angle = phases[i]+day*2*Math.PI/periods[i];
        dot.setAttribute('cx',(180+radii[i][0]*Math.cos(angle)).toFixed(2));
        dot.setAttribute('cy',(98+radii[i][1]*Math.sin(angle)).toFixed(2));
      });
      const value = day > 0 ? '+'+day : day < 0 ? '−'+Math.abs(day) : '0';
      const chinese = document.documentElement.lang.startsWith('zh');
      output.value = value+(chinese?' 天':' d');
      slider.setAttribute('aria-valuetext',value+(chinese?' 天':' days'));
    };
    slider.disabled = false;
    let timer = 0;
    const setPlayLabel = () => {
      const active = Boolean(timer);
      if (!play || !playText) return;
      play.setAttribute('aria-pressed',String(active));
      play.querySelector('.play-symbol').textContent = active ? 'Ⅱ' : '▶';
      playText.textContent = document.documentElement.lang.startsWith('zh')
        ? (active?'暂停时间':'让时间流动') : (active?'Pause time':'Play time');
    };
    const stop = () => { if (timer) clearInterval(timer); timer = 0; setPlayLabel(); };
    if (play) {
      play.disabled = false;
      play.addEventListener('click',() => {
        if (timer) { stop(); return; }
        timer = setInterval(() => {
          const day = Number(slider.value);
          slider.value = String(day >= 180 ? -180 : day + 1);
          render();
        }, 100);
        setPlayLabel();
      });
      document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();});
    }
    slider.addEventListener('input', () => {
      stop();
      render();
      try { localStorage.setItem(key,slider.value); } catch {}
    });
    document.addEventListener('lylanguage',()=>{render();setPlayLabel();});
    render();
  }
  const hero = document.querySelector('.hero');
  if (!hero) return;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const fine = matchMedia('(pointer: fine)');
  let frame = 0,x = 0,y = 0;
  const apply = () => {
    frame = 0;
    const enabled = !reduced.matches && fine.matches && innerWidth>760;
    const scrolling = !reduced.matches;
    hero.style.setProperty('--hero-x',(enabled?x:0)+'px');
    hero.style.setProperty('--hero-y',(enabled?y:0)+'px');
    hero.style.setProperty('--hero-scroll',(scrolling?Math.min(34,Math.max(0,scrollY)*.11):0)+'px');
    hero.style.setProperty('--sky-x',(enabled?-x*.7:0)+'px');
    hero.style.setProperty('--sky-y',(enabled?-y*.7:0)+'px');
  };
  const schedule = () => { if (!frame) frame=requestAnimationFrame(apply); };
  hero.addEventListener('pointermove',event => {
    if (event.pointerType !== 'mouse' || reduced.matches) return;
    const bounds = hero.getBoundingClientRect();
    x = ((event.clientX-bounds.left)/bounds.width-.5)*30;
    y = ((event.clientY-bounds.top)/bounds.height-.5)*20;
    schedule();
  },{passive:true});
  hero.addEventListener('pointerleave',()=>{x=0;y=0;schedule();});
  window.addEventListener('scroll',schedule,{passive:true});
  reduced.addEventListener('change',schedule);
  fine.addEventListener('change',schedule);
  if ('IntersectionObserver' in window && !reduced.matches) {
    const observer = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          if (!reduced.matches) entry.target.classList.add('section-arrived');
          observer.unobserve(entry.target);
        }
      });
    },{threshold:.08});
    document.querySelectorAll('main .section').forEach(section=>observer.observe(section));
  }
})();
