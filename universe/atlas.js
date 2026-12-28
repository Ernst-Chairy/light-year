(() => {
  "use strict";
  const doc = document.documentElement;
  const toggle = document.getElementById("language");
  const readLanguage = () => { try { return localStorage.getItem("light-year-atlas-language"); } catch (_) { return null; } };
  const changeLanguage = lang => { doc.lang = lang; toggle.textContent = lang === "en" ? "中文" : "English"; toggle.setAttribute("aria-label", lang === "en" ? "Switch to Chinese" : "切换为英文"); try {localStorage.setItem("light-year-atlas-language",lang);} catch (_) {} };
  changeLanguage(readLanguage() === "en" ? "en" : "zh-CN");
  toggle.addEventListener("click", () => changeLanguage(doc.lang === "en" ? "zh-CN" : "en"));
  let planetFilter = "all", rocketFilter = "all";
  const query = document.getElementById("planet-search");
  const worldCards = [...document.querySelectorAll(".world-card")];
  const rocketCards = [...document.querySelectorAll(".rocket")];
  const setState = (selector,active) => document.querySelectorAll(selector).forEach(b => { const selected = b.dataset.filter === active; b.classList.toggle("active", selected); b.setAttribute("aria-pressed", String(selected)); });
  const showPlanets = () => {
    const term = query.value.trim().toLowerCase();
    let matches = 0;
    worldCards.forEach(card => { const show = (planetFilter === "all" || card.dataset.group === planetFilter) && card.dataset.search.toLowerCase().includes(term); card.hidden = !show; if (show) matches++; });
    document.getElementById("planet-empty").hidden = matches > 0;
    setState(".planet-filter",planetFilter);
  };
  document.querySelectorAll(".planet-filter").forEach(b => b.addEventListener("click", () => {planetFilter=b.dataset.filter; showPlanets();}));
  query.addEventListener("input",showPlanets);
  document.querySelectorAll(".rocket-filter").forEach(b => b.addEventListener("click", () => {rocketFilter=b.dataset.filter; setState(".rocket-filter",rocketFilter); rocketCards.forEach(card => {card.hidden = rocketFilter !== "all" && card.dataset.status !== rocketFilter;});}));
  function revealHash() { const target = worldCards.find(c => "#" + c.id === location.hash); if (target && target.hidden) { planetFilter="all";query.value="";showPlanets(); target.scrollIntoView(); } }
  window.addEventListener("hashchange", revealHash);
})();