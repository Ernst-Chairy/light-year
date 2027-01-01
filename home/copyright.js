// Current civil year; no third-party requests, storage or changes to credits.
(() => {
  'use strict';
  const labels = document.querySelectorAll('footer [data-copyright-year]');
  if (!labels.length) return;
  let timer;
  function update() {
    clearTimeout(timer);
    const now = new Date(), year = now.getFullYear();
    labels.forEach(label => { label.textContent = String(year); });
    // Also handle an already-open tab across the New Year. Refresh on return
    // from a suspended tab or the back/forward cache.
    const next = new Date(year + 1, 0, 1);
    timer = setTimeout(update, Math.min(86400000, Math.max(20, next - now + 20)));
  }
  window.addEventListener('pageshow', update);
  document.addEventListener('visibilitychange', () => {
    if (!document.hidden) update();
  });
  update();
})();
