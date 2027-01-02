/* A calm, user-controlled decorative light layer. No history or locale state. */
(() => {
  const control=document.querySelector('.epoch-light-toggle');
  if(!control)return;
  const key='light-year.epoch.still';
  let still=false;
  try{still=localStorage.getItem(key)==='true'}catch(e){}
  function apply(){
    document.body.toggleAttribute('data-epoch-still',still);
    control.setAttribute('aria-pressed',String(still));
  }
  control.addEventListener('click',()=>{
    still=!still;apply();
    try{localStorage.setItem(key,String(still))}catch(e){}
  });
  apply();
})();
