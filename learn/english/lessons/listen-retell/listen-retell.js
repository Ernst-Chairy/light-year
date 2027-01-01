// Independent, ephemeral practice. No microphone, recognition, storage, requests or autoplay.
// The API's localService flag is the affirmative gate; no default/remote voice is allowed.
(() => {
  "use strict";
  const root = document.getElementById("listen-retell");
  if (!root) return;
  const synth = window.speechSynthesis;
  const panels = [...root.querySelectorAll(".retell-case")];
  const choices = [...root.querySelectorAll(".retell-choice")];
  const tr = (zh, en) => document.documentElement.lang.startsWith("zh") ? zh : en;
  const q = (panel, selector) => panel.querySelector(selector);
  const states = new Map(panels.map(p => [p, {message: "ready", reading: false, seconds: 60}]));
  let active = panels[0], utterance = null, utteranceVoice = null, audioState = "idle";
  let serial = 0, startWatch = 0, ticker = 0, deadline = 0;
  function voices() {
    try {
      if (!synth || typeof window.SpeechSynthesisUtterance !== "function" ||
          typeof synth.speak !== "function" || typeof synth.getVoices !== "function") return [];
      return synth.getVoices().filter(v => v && v.localService === true && /^en(?:[-_]|$)/i.test(v.lang || ""));
    } catch (_) { return []; }
  }
  function selectedVoice() {
    const found = voices();
    return found.find(v => v.default) || found.find(v => /^en[-_]?(US|GB)$/i.test(v.lang)) || found[0] || null;
  }
  function copy(key) {
    return ({
      ready: tr("先听一遍；也可以选择阅读备用练习。", "Listen once, or use the reading alternative."),
      starting: tr("正在启动本机英语语音…", "Starting the on-device English voice…"),
      playing: tr("正在朗读。不要提前打开核对。", "Listening in progress. Keep the review closed."),
      paused: tr("已暂停朗读。可继续，或停止后重新听。", "Playback paused. Resume, or stop and listen again."),
      stopped: tr("朗读已停止。可重新听一遍。", "Playback stopped. You can listen again."),
      heard: tr("听完后，先根据提示用自己的话复述。", "Listening completed. Retell in your own words using the prompts."),
      noVoice: tr("目前没有可用的本机英语语音；请选择阅读后遮挡。", "No on-device English voice is available right now; use read and cover."),
      error: tr("本机朗读未能完成；可用阅读备用练习。", "On-device playback did not complete; use the reading alternative."),
      reading: tr("先阅读一遍，再按按钮遮挡原文。", "Read once, then press the button to cover the text."),
      retell: tr("原文已遮挡。现在用四个提示复述。", "The text is covered. Retell using the four prompts."),
      timing: tr("计时中，请用英语自然复述。", "Timer running. Retell naturally in English."),
      timed: tr("60秒已到；准备好后打开核对。", "Sixty seconds are up; open the review when ready."),
      timerStopped: tr("计时已停止。可以继续练习。", "Timer stopped. Continue practising when ready."),
      review: tr("检查你表达的意思，而不必逐字匹配。", "Compare meaning, not exact wording."),
      interrupted: tr("练习已暂停并清理，回来后可重新开始。", "Practice stopped and cleared; start again when ready.")
    })[key] || "";
  }
  function paint() {
    const st = states.get(active), available = Boolean(selectedVoice());
    const haveAudio = utterance !== null;
    const availability = q(active,".retell-availability"), voiceMessage = available ?
      tr("浏览器已报告可用的本机英语语音。只在点击后朗读。", "An on-device English voice is reported by this browser. Audio starts only on request.") :
      tr("未检测到本机英语语音。可使用下方阅读备用方式，不使用云端语音。", "No on-device English voice detected. Use the reading alternative; no cloud voice is used.");
    if (availability.textContent !== voiceMessage) availability.textContent = voiceMessage;
    q(active,".retell-play").disabled = !available || haveAudio;
    q(active,".retell-pause").disabled = !haveAudio || audioState === "starting";
    q(active,".retell-pause").textContent = audioState === "paused" ? tr("继续","Resume") : tr("暂停","Pause");
    q(active,".retell-stop").disabled = !haveAudio;
    const read = q(active,".retell-read");
    read.textContent = st.reading ? tr("遮挡原文，开始复述","Cover text and retell") : tr("备用：阅读原文","Alternative: read once");
    read.setAttribute("aria-expanded", String(st.reading));
    q(active,".retell-preview").hidden = !st.reading;
    q(active,".retell-clock").textContent = Math.floor(st.seconds / 60).toString().padStart(2,"0") + ":" + (st.seconds % 60).toString().padStart(2,"0");
    q(active,".retell-timer").textContent = ticker ? tr("停止计时","Stop timer") : tr("开始60秒计时","Start 60-second timer");
    const message = copy(st.message), status = q(active,".retell-status");
    if (status.textContent !== message) status.textContent = message;
  }
  function sayState(key) { states.get(active).message = key; paint(); }
  function clearStartWatch() { clearTimeout(startWatch); startWatch = 0; }
  function cancelAudio() {
    clearStartWatch();
    if (!utterance) return false;
    ++serial; const wasPaused = audioState === "paused"; utterance = null; utteranceVoice = null; audioState = "idle";
    try {
      synth.cancel();
      // Some engines retain paused=true after cancelling their utterance queue.
      if (wasPaused && synth.paused) synth.resume();
    } catch (_) {}
    return true;
  }
  function finishAudio(token, key) {
    if (token !== serial || !utterance) return;
    cancelAudio(); sayState(key);
  }
  function stopTimer(reset = false) {
    const running = !!ticker;
    clearInterval(ticker); ticker = 0; deadline = 0;
    if (reset) states.get(active).seconds = 60;
    return running;
  }
  function closePreview(panel) {
    const st = states.get(panel);
    st.reading = false; q(panel,".retell-preview").hidden = true; q(panel,".retell-preview-text").textContent = "";
  }
  function resetPanel(panel) {
    closePreview(panel);
    q(panel,".retell-review").open = false;
    panel.querySelectorAll(".retell-checks input").forEach(input => {input.checked = false;});
    const st = states.get(panel); st.seconds = 60; st.message = "ready";
  }
  function freshAttempt() {
    cancelAudio(); stopTimer(true); resetPanel(active);
  }
  function listen() {
    const voice = selectedVoice();
    if (!voice) { sayState("noVoice"); return; }
    freshAttempt();
    let pending;
    try {
      pending = new SpeechSynthesisUtterance(q(active,".retell-transcript").textContent.trim());
      pending.voice = voice;
      pending.lang = voice.lang;
      pending.rate = 0.94;
      // Explicitly set and check the voice object again: never rely on the default.
      if (!pending.voice || pending.voice.localService !== true || !/^en(?:[-_]|$)/i.test(pending.voice.lang || "")) {
        sayState("noVoice"); return;
      }
    } catch (_) { sayState("error"); return; }
    const token = ++serial;
    utterance = pending; utteranceVoice = voice; audioState = "starting";
    pending.onstart = () => { if (token !== serial || !utterance) return; clearStartWatch(); audioState = "playing"; sayState("playing"); };
    pending.onend = () => finishAudio(token, "heard");
    pending.onerror = () => finishAudio(token, "error");
    sayState("starting");
    startWatch = setTimeout(() => finishAudio(token,"error"), 10000);
    try { synth.speak(pending); }
    catch (_) { finishAudio(token,"error"); }
  }
  function pauseOrResume() {
    if (!utterance || audioState === "starting") return;
    try {
      if (audioState === "paused") { synth.resume(); audioState = "playing"; sayState("playing"); }
      else { synth.pause(); audioState = "paused"; sayState("paused"); }
    } catch (_) { cancelAudio(); sayState("error"); }
  }
  function readOrCover() {
    const st = states.get(active);
    if (st.reading) { closePreview(active); sayState("retell"); return; }
    freshAttempt();
    st.reading = true;
    q(active,".retell-preview-text").textContent = q(active,".retell-transcript").textContent;
    sayState("reading");
  }
  function startOrStopTimer() {
    if (ticker) { stopTimer(false); sayState("timerStopped"); return; }
    cancelAudio(); closePreview(active);
    q(active,".retell-review").open = false;
    active.querySelectorAll(".retell-checks input").forEach(i => {i.checked = false;});
    const st = states.get(active); st.seconds = 60;
    deadline = performance.now() + 60000;
    ticker = setInterval(() => {
      const next = Math.max(0, Math.ceil((deadline - performance.now()) / 1000));
      if (next === st.seconds) return;
      st.seconds = next;
      if (!next) { stopTimer(false); sayState("timed"); } else paint();
    }, 250);
    sayState("timing");
  }
  function select(panel) {
    if (active === panel) return;
    freshAttempt();
    active = panel; resetPanel(active);
    for (const p of panels) p.hidden = p !== active;
    for (const b of choices) b.setAttribute("aria-pressed", String(b.dataset.case === active.dataset.casePanel));
    paint();
  }
  for (const p of panels) {
    q(p,".retell-workbench").hidden = false;
    q(p,".retell-reset").hidden = false;
    q(p,".retell-play").addEventListener("click", () => { if(active===p) listen(); });
    q(p,".retell-pause").addEventListener("click", () => { if(active===p) pauseOrResume(); });
    q(p,".retell-stop").addEventListener("click", () => { if(active===p && cancelAudio()) sayState("stopped"); });
    q(p,".retell-read").addEventListener("click", () => { if(active===p) readOrCover(); });
    q(p,".retell-timer").addEventListener("click", () => { if(active===p) startOrStopTimer(); });
    q(p,".retell-reset").addEventListener("click", () => { if(active===p){freshAttempt();paint();} });
    q(p,".retell-review").addEventListener("toggle", () => {
      if (p === active && q(p,".retell-review").open) {
        cancelAudio(); stopTimer(false); closePreview(p); sayState("review");
      }
    });
    p.hidden = p !== active;
  }
  root.querySelector(".retell-selector").hidden = false;
  choices.forEach(b => b.addEventListener("click", () => {
    const panel = panels.find(p => p.dataset.casePanel === b.dataset.case);
    if (panel) select(panel);
  }));
  function interrupted() {
    const audio = cancelAudio(), timing = stopTimer(true);
    if (audio || timing) { closePreview(active); sayState("interrupted"); }
    else paint();
  }
  // Voice inventories can arrive asynchronously or change with OS settings.
  synth?.addEventListener?.("voiceschanged", () => {
    if (utteranceVoice && !voices().some(v => v.voiceURI === utteranceVoice.voiceURI && v.lang === utteranceVoice.lang)) {
      cancelAudio(); sayState("noVoice");
    } else paint();
  });
  new MutationObserver(interrupted).observe(document.documentElement,{attributes:true,attributeFilter:["lang"]});
  document.addEventListener("visibilitychange", () => { if (document.hidden) interrupted(); });
  window.addEventListener("pagehide", interrupted);
  paint();
})();
