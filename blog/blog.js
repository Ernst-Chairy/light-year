(() => {
  'use strict';
  const key = 'light-year.language';
  const button = document.querySelector('#blog-language');
  const labels = Array.from(document.querySelectorAll('[data-en]'), el => [el, el.textContent, el.dataset.en]);
  const input = document.querySelector('#blog-search');
  const status = document.querySelector('#search-status');
  const cards = Array.from(document.querySelectorAll('[data-search]'));
  let english = false;
  const filter = () => {
    if (!input) return;
    const terms = input.value.trim().toLocaleLowerCase().split(/\s+/);
    let count = 0;
    for (const card of cards) {
      card.hidden = !terms.every(term => card.dataset.search.toLocaleLowerCase().includes(term));
      if (!card.hidden) count++;
    }
    status.textContent = english ? count + (count === 1 ? ' article' : ' articles') : '共 ' + count + ' 篇文章';
  };
  function setLanguage(en) {
    english = en;
    document.documentElement.lang = en ? 'en' : 'zh-CN';
    for (const [el,zh,other] of labels) el.textContent = en ? other : zh;
    button.textContent = en ? '中' : 'EN';
    button.setAttribute('aria-label', en ? '切换为中文' : 'Switch to English');
    if (input) input.placeholder = en ? input.dataset.placeholderEn : '标题、日期、正文关键词';
    filter();
  }
  function readLanguage() {
    try { return localStorage.getItem(key) === 'en'; } catch { return false; }
  }
  button.addEventListener('click', () => {
    setLanguage(!english);
    try { localStorage.setItem(key, document.documentElement.lang); } catch {}
  });
  input?.addEventListener('input', filter);
  window.addEventListener('pageshow', () => setLanguage(readLanguage()));
  window.addEventListener('storage', event => { if (event.key === key) setLanguage(readLanguage()); });
  setLanguage(readLanguage());
})();
