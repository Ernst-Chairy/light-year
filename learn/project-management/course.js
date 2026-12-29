/* Generated from the same schedule and expense inputs as the lesson. */
(() => {
  'use strict';
  const data = {"baseline":{"rows":{"A":[0,2,0],"B":[2,6,0],"C":[2,5,1],"D":[6,8,0],"E":[8,9,0]},"finish":9,"direct":48000,"headroom":7000,"late":0,"loss":0,"total":48000},"hold":{"rows":{"A":[0,2,0],"B":[2,9,0],"C":[2,5,4],"D":[9,11,0],"E":[11,12,0]},"finish":12,"direct":48000,"headroom":7000,"late":2,"loss":8000,"total":56000},"vendor":{"rows":{"A":[0,2,0],"B":[2,7,0],"C":[2,5,2],"D":[7,9,0],"E":[9,10,0]},"finish":10,"direct":54000,"headroom":1000,"late":0,"loss":0,"total":54000},"training":{"rows":{"A":[0,2,0],"B":[2,9,0],"C":[2,3,6],"D":[9,11,0],"E":[11,12,0]},"finish":12,"direct":50000,"headroom":5000,"late":2,"loss":8000,"total":58000}};
  const select = document.getElementById('pm-scenario');
  if (!select) return;
  const fmt = new Intl.NumberFormat('en-US');
  function render(){
    const s=data[select.value]; if(!s)return;
    for(const key of ['finish','late','direct','headroom','loss','total']) document.getElementById('metric-'+key).textContent=fmt.format(s[key]);
    for(const el of document.querySelectorAll('[data-interval]')){ const [start,end]=s.rows[el.dataset.interval]; el.textContent=start+'–'+end; }
    for(const el of document.querySelectorAll('.gantt-cell[data-task]')){
      const [start,end,float]=s.rows[el.dataset.task], day=Number(el.dataset.day);
      el.classList.toggle('critical',start<day&&day<=end&&float===0);
      el.classList.toggle('scheduled',start<day&&day<=end&&float!==0);
    }
  }
  select.addEventListener('change',render);
  render();
})();
