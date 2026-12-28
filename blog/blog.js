(() => {
  'use strict';
  const key = 'light-year.language';
  const button = document.querySelector('#blog-language');
  const labels = Array.from(document.querySelectorAll('[data-en]'), el => [el, el.textContent, el.dataset.en]);
  const input = document.querySelector('#blog-search');
  const status = document.querySelector('#search-status');
  const topic = document.querySelector('#blog-topic');
  const date = document.querySelector('#blog-date');
  const total = document.querySelector('#journal-total');
  const empty = document.querySelector('#blog-empty');
  const panel = document.querySelector('.filter-panel');
  const cards = Array.from(document.querySelectorAll('.journal-card[data-search]'));
  let english = false;
  function filter(sync = false) {
    if (!input || !topic || !date) return;
    const terms = input.value.trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);
    let count = 0;
    for (const card of cards) {
      card.hidden = !(terms.every(term => card.dataset.search.toLocaleLowerCase().includes(term))
        && (!topic.value || card.dataset.topics.split(" ").includes(topic.value))
        && (!date.value || card.dataset.date.startsWith(date.value)));
      if (!card.hidden) count++;
    }
    status.textContent = english ? count + (count === 1 ? ' article' : ' articles') : '共 ' + count + ' 篇文章';
    if(total) total.textContent = String(count).padStart(2,'0');
    if(empty) empty.hidden = count !== 0;
    if(sync) {
      const url = new URL(panel.dataset.route || (location.hostname === 'journal.light-year.space' ? '/' : '/blog/'),location.origin);
      if(topic.value) url.searchParams.set('topic',topic.value);
      if(date.value) url.searchParams.set('date',date.value);
      if(input.value.trim()) url.searchParams.set('q',input.value.trim());
      try {history.replaceState(null,'',url.pathname+url.search+location.hash);} catch {}
    }
  }
  function readFilters(){
    if(!panel) return;
    const params = new URLSearchParams(location.search);
    const legacy = location.pathname !== '/blog/' && location.pathname !== '/blog/index.html';
    const tag = params.get('topic') ?? (legacy ? panel.dataset.defaultTopic : '');
    const period = params.get('date') ?? (legacy ? panel.dataset.defaultDate : '');
    topic.value = Array.from(topic.options).some(o=>o.value===tag)?tag:'';
    date.value = Array.from(date.options).some(o=>o.value===period)?period:'';
    input.value = params.get('q') || '';
    filter();
  }
  function setLanguage(en) {
    english = en;
    document.documentElement.lang = en ? 'en' : 'zh-CN';
    for (const [el,zh,other] of labels) el.textContent = en ? other : zh;
    if(button) {
      button.textContent = en ? '中' : 'EN';
      button.setAttribute('aria-label', en ? '切换为中文' : 'Switch to English');
    }
    if (input) input.placeholder = en ? input.dataset.placeholderEn : '标题、日期、正文关键词';
    filter();
    document.dispatchEvent(new Event('lylanguage'));
  }
  function readLanguage() {
    try { return localStorage.getItem(key) === 'en'; } catch { return false; }
  }
  button?.addEventListener('click', () => {
    setLanguage(!english);
    try { localStorage.setItem(key, document.documentElement.lang); } catch {}
  });
  input?.addEventListener('input', () => filter(true));
  topic?.addEventListener('change', () => filter(true));
  date?.addEventListener('change', () => filter(true));
  document.querySelector('#blog-reset')?.addEventListener('click', () => {
    input.value='';topic.value='';date.value='';filter(true);
  });
  window.addEventListener('popstate',readFilters);
  window.addEventListener('pageshow', () => {readFilters();setLanguage(readLanguage());});
  window.addEventListener('storage', event => { if (event.key === key) setLanguage(readLanguage()); });
  readFilters();
  setLanguage(readLanguage());
})();
