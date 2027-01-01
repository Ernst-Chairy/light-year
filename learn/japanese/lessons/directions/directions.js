// Independent local practice. No storage, networking, audio or navigation advice.
(() => {
  "use strict";
  const root = document.getElementById("directions");
  if (!root) return;
  const questions = [...root.querySelectorAll("[data-direction-question]")];
  const map = document.getElementById("direction-map");
  const storage = new Map(questions.map(q => [q,{selected:null,revealed:false}]));
  const tr = (zh,en) => document.documentElement.lang.startsWith("zh") ? zh : en;
  function feedback(state, correct) {
    if (state.selected === null) return state.revealed ?
      tr("已显示答案。准备好后可重新尝试。","Answer revealed. Try again when ready.") : "";
    return correct ? tr("理解正确。读一遍完整日语句子。","Correct. Read the full Japanese sentence aloud.") :
      tr("还差一点。对照下方解析，再选一次。","Not quite. Compare the explanation and try again.");
  }
  function paint(question) {
    const state=storage.get(question);
    const opts=[...question.querySelectorAll("[data-option]")];
    const selected=opts.find(b=>b.dataset.option===state.selected);
    const correct=selected?.dataset.correct==="true";
    for(const b of opts){
      const chosen=b===selected;
      b.setAttribute("aria-pressed",String(chosen));
      b.classList.toggle("direction-selected",chosen);
      b.classList.toggle("direction-correct",state.revealed && b.dataset.correct==="true");
      b.classList.toggle("direction-incorrect",chosen && !correct);
    }
    question.querySelector(".direction-feedback").textContent=feedback(state,correct);
    if(question.dataset.directionQuestion==="route") {
      if(selected?.dataset.routeChoice) map.dataset.choice=selected.dataset.routeChoice;
      else delete map.dataset.choice;
    }
  }
  for(const question of questions){
    const state=storage.get(question), details=question.querySelector(".direction-answer");
    question.querySelector(".direction-options").hidden=false;
    question.querySelectorAll("[data-option]").forEach(button=>button.addEventListener("click",()=>{
      state.selected=button.dataset.option;
      state.revealed=true;
      details.open=true;paint(question);
    }));
    details.addEventListener("toggle",()=>{
      if(details.open){state.revealed=true;paint(question);}
    });
    paint(question);
  }
  const reset=root.querySelector(".direction-reset");
  reset.hidden=false;
  reset.addEventListener("click",()=>{
    for(const question of questions){
      const state=storage.get(question);state.selected=null;state.revealed=false;
      question.querySelector(".direction-answer").open=false;
      paint(question);
    }
    // Preserve keyboard navigation: return focus to the first fresh question.
    questions[0].querySelector("[data-option]").focus({preventScroll:true});
    questions[0].scrollIntoView({block:"start",behavior:"auto"});
  });
  new MutationObserver(()=>questions.forEach(paint)).observe(document.documentElement,{attributes:true,attributeFilter:["lang"]});
})();
