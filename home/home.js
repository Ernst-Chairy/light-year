/* BEGIN shared language preference (generated) */
/* Shared language preference. Bundled into each public controller by scripts/sync_language.py. */
(() => {
  'use strict';
  const key = 'light-year.language', cookie = 'ly_language';
  const valid = value => value === 'en' || value === 'zh-CN';
  const onPublicHost = () => {
    const host = globalThis.location?.hostname?.toLowerCase() || '';
    return globalThis.location?.protocol === 'https:' &&
      (host === 'light-year.space' || host.endsWith('.light-year.space'));
  };
  function deviceLanguage() {
    const primary = globalThis.navigator?.languages?.[0] || globalThis.navigator?.language || '';
    return /^zh(?:[-_]|$)/i.test(primary) ? 'zh-CN' : 'en';
  }
  function read() {
    // Domain preference exists only after deliberate language selection or entry into a legacy room.
    try {
      const stored = (document.cookie || '').split(';').map(part => part.trim())
        .find(part => part.startsWith(cookie + '='));
      const value = stored?.slice(cookie.length + 1);
      if (onPublicHost() && valid(value)) return value;
    } catch {}
    // Preserve previous per-origin preferences, and support disabled cookies.
    try {
      const value = localStorage.getItem(key);
      if (valid(value)) return value;
    } catch {}
    return deviceLanguage();
  }
  function remember(value) {
    if (!valid(value)) return;
    try {
      if (onPublicHost()) document.cookie =
        cookie + '=' + value + '; Domain=light-year.space; Path=/; Max-Age=31536000; SameSite=Lax; Secure';
    } catch {}
    try { localStorage.setItem(key, value); } catch {}
  }
  // A native edition must carry its language into older bilingual pages.
  // Visiting an edition URL alone never changes the stored preference.
  // Captured navigation also keeps legacy "back to room" links in that language.
  if (!globalThis.LightYearLanguage && globalThis.document?.addEventListener) {
    const rooms = new Set(['learn','career','universe','epoch','blog','explore','projects']);
    const hosts = new Set([...rooms,'journal','atlas','finance','market']);
    document.addEventListener('click', event => {
      const anchor = event.target?.closest?.('a[href]');
      if (!anchor || anchor.hasAttribute('download')) return;
      const raw = anchor.getAttribute('href');
      if (!raw || raw.startsWith('#')) return;
      const url = new URL(anchor.href, location.href);
      const publicHost = url.protocol === 'https:' && (url.hostname === 'light-year.space' || url.hostname.endsWith('.light-year.space'));
      if (url.origin !== location.origin && !publicHost) return;
      if (!['http:','https:'].includes(url.protocol)) return;
      const lang = /^zh/i.test(document.documentElement.lang) ? 'zh-CN' : 'en';
      const path = url.pathname;
      const room = path.match(/^\/([^/]+)\/$/)?.[1];
      const host = url.hostname.split('.')[0];
      const roomRoot = path === '/' || (room && rooms.has(room)) || path === '/about/';
      const nativeRoot = roomRoot || /^\/(?:zh\/|zh\/about\/|(?:learn|career|universe|epoch|blog|explore|projects)\/zh\/)$/.test(path);
      if (lang === 'zh-CN' && roomRoot) {
        // About lives under /zh/about/; independent rooms use /room/zh/.
        url.pathname = path === '/about/' ? '/zh/about/' : path + 'zh/';
        anchor.href = url.href;
      }
      const fromNative = document.body?.dataset?.gateway || document.body?.dataset?.edition;
      const routeRoom = path.match(/^\/([^/]+)\//)?.[1];
      if (fromNative && !nativeRoot && path.endsWith('/') &&
          (['learn','career','universe','epoch','blog','explore','orrery','harbor','postcards'].includes(routeRoom) ||
           (publicHost && hosts.has(host) && ['learn','career','universe','epoch','journal','explore'].includes(host)))) {
        remember(lang);
      }
    }, true);
  }
  globalThis.LightYearLanguage = Object.freeze({read, remember, deviceLanguage});
})();
/* END shared language preference (generated) */
(() => {
  'use strict';

  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));
  const root = document.documentElement;
  const header = $('.masthead');
  const nav = $('nav');
  const navLinks = $$('a', nav);
  const toggle = $('#menu-toggle');
  const dialog = $('#finder');
  const input = $('#query');
  const results = $('#matches');
  const langKey = 'light-year.language';
  let english = false;

  // Keep the text in the document readable even when scripts or storage are unavailable.
  function rememberText(element) {
    element.dataset.zh ??= element.textContent;
  }
  $$('[data-en]').forEach(rememberText);
  $$('[data-label-en]').forEach(el => { el.dataset.labelZh ??= el.getAttribute('aria-label'); });

  function setLanguage(useEnglish) {
    english = useEnglish;
    root.lang = english ? 'en' : 'zh-Hans';
    $$('[data-en]').forEach(el => { el.textContent = english ? el.dataset.en : el.dataset.zh; });
    $$('[data-label-en]').forEach(el => {
      el.setAttribute('aria-label', english ? el.dataset.labelEn : el.dataset.labelZh);
    });
    input.placeholder = english ? 'Try “light” or “Victoria”' : '输入关键词，例如「光年」';
    if (dialog.open) updateResults();
    document.dispatchEvent(new Event('lylanguage'));
  }

  $('#language').addEventListener('click', () => {
    LightYearLanguage.remember(english ? 'zh-CN' : 'en');
    location.assign(document.body.dataset.altUrl + location.search + location.hash);
  });

  function menu(open) {
    toggle.setAttribute('aria-expanded', String(open));
    $('use', toggle).setAttribute('href', open ? '#close' : '#menu');
    header.classList.toggle('nav-open', open);
  }

  toggle.addEventListener('click', () => menu(!header.classList.contains('nav-open')));
  document.addEventListener('click', event => {
    if (!toggle.contains(event.target)) menu(false);
  });
  document.addEventListener('focusin', event => {
    if (!header.contains(event.target)) menu(false);
  });

  const localLinks = navLinks.filter(a => a.getAttribute('href').startsWith('#'));
  const sections = localLinks.map(a => $(a.hash));
  function updateNav() {
    header.classList.toggle('scrolled', window.scrollY > 32);
    let index = 0;
    const currentLine = header.offsetHeight + Math.min(145, innerHeight * .21);
    sections.forEach((section, i) => {
      if (section.getBoundingClientRect().top <= currentLine) index = i;
    });
    if (window.scrollY + innerHeight >= root.scrollHeight - 3) {
      // Two short sections can share the same end-of-page scroll position.
      const destination = localLinks.findIndex(link => link.hash === location.hash);
      const atTarget = destination >= 0 &&
        sections[destination].getBoundingClientRect().top >= header.offsetHeight - 3;
      index = atTarget ? destination : sections.length - 1;
    }
    localLinks.forEach((a, i) => {
      if (i === index) a.setAttribute('aria-current', 'location');
      else a.removeAttribute('aria-current');
    });
  }

  let pending = false;
  function scheduleNav() {
    if (pending) return;
    pending = true;
    requestAnimationFrame(() => { pending = false; updateNav(); });
  }
  addEventListener('scroll', scheduleNav, {passive:true});
  addEventListener('hashchange', scheduleNav);
  addEventListener('resize', () => {
    if (innerWidth > 760) menu(false);
    scheduleNav();
  });

  function copy(el) {
    return {zh: el.dataset.zh || el.textContent, en: el.dataset.en || el.textContent};
  }
  function localized(pair) {
    return english ? pair.en : pair.zh;
  }

  // The Home article shelf is pre-rendered from the ordinary published index.
  // Atom remains a search source, never a second renderer for the shelf.
  const original = $$('.post').map(link => ({
    path: new URL(link.dataset.zhHref || link.href).pathname,
    enPath: new URL(link.dataset.enHref || link.href).pathname,
    title: copy($('h3', link)),
    date: $('time', link).dateTime,
    tag: copy($('.meta span', link)),
    desc: copy($('p', link)),
    image: $('img', link).getAttribute('src')
  }));
  original.push({
    path: '/2025/03/12/hello-world/',
    title: {zh: 'Hello World', en: 'Hello World'},
    date: '2025-03-12',
    image: '/home/art/terminal.webp',
    tag: {zh: '建站历史', en: 'Site history'},
    desc: {zh: '保留原建站示例，现已迁移为静态博客。', en: 'The historical starter post; the blog now uses static pages.'}
  });
  const projects = $$('.project, .destination').map(link => ({
    path: link.getAttribute('href'),
    title: copy($('h3', link)),
    tag: link.dataset.destination ? {zh:'互动探索',en:'Explore'} : {zh:'个人项目',en:'Project'},
    terms: link.dataset.terms || ({harbor:'游戏 模拟 经营 game strategy',postcards:'照片 邮戳 postcard photo',orrery:'天文 宇宙 太空 planets astronomy'})[link.dataset.destination],
    desc: copy($('p', link)),
    image: $('img', link).getAttribute('src'),
    external: link.target === '_blank'
  }));
  projects.push({path:root.lang==='en'?'https://career.light-year.space/':'https://career.light-year.space/zh/',title:{zh:'远航 · 职业探索',en:'Career Compass'},tag:{zh:'职业',en:'Career'},terms:'职业 项目管理 经营分析 数据分析 商业智能 金融 职业方向 career business analysis project management finance',desc:{zh:'职业方向与可验证的成果清单',en:'Career paths and evidence-based practice'},image:'/home/art/study.webp'});
  // Career's public research dossiers and radar are distinct from the Learn practice labs.
  // These shared bilingual readers use the remembered edition, not invented /zh/ routes.
  for (const [route, zh, en, descZh, descEn, terms, tagZh, tagEn] of [
    ['jobs/', '2027 校招岗位雷达', '2027 graduate job radar', '核验招聘来源、职位资格及海外派驻类型', 'Verified recruitment sources, eligibility and overseas assignment types', '求职 招聘 校招 岗位 实习 职位 海外工作 应届生 job search recruitment careers vacancies graduate recruitment', '岗位', 'Jobs'],
    ['jobs/briefings/', '校招日报', 'Graduate job briefings', '招聘动向、技能要求与面试准备', 'Hiring developments, skills and interview preparation', '职业 日报 简历 面试 工作岗位 招聘总结 career briefing job digest interview resume CV', '日报', 'Briefings'],
    ['cases/business-performance/', '跨境业务经营分析', 'Cross-border business performance', 'Global-e 真实季度财务与欧洲电商调查分析', 'Global-e reported quarterly performance and European e-commerce survey', '真实数据 Global-e Eurostat 经营分析 跨境业务 收入 毛利 费用 盈利归因 电商 季度 Excel SQL Python 数据集 real data revenue gross margin monetization earnings business analysis portfolio', '研究案例', 'Research case'],
    ['cases/market-entry-project/', '东南亚市场进入与海外项目管理', 'Southeast Asia market entry', '五国十五年世界银行数据与真实物流项目证据', 'Fifteen years of World Bank data and documented logistics project evidence', '真实数据 海外项目管理 东南亚 越南 泰国 马来西亚 物流 京东 World Bank Vietnam Thailand Malaysia logistics overseas project management portfolio', '研究案例', 'Research case']
  ]) {
    projects.push({path:'https://career.light-year.space/'+route,title:{zh,en},
      tag:{zh:tagZh,en:tagEn},desc:{zh:descZh,en:descEn},terms,image:'/home/art/study.webp'});
  }
  projects.push({ path: root.lang==='en'?'https://learn.light-year.space/':'https://learn.light-year.space/zh/', title: {zh:'学习空间',en:'Learning space'}, tag:{zh:'学习',en:'Learn'}, terms:'课程 学习路线 英语 日语 数据技能 programming SQL language courses roadmap', desc:{zh:'课程展馆与学习路线',en:'Course collection and learning pathways'},image:'/home/art/study.webp' });
  projects.push({ path:'https://learn.light-year.space/non-life/', title:{zh:'非寿险精算',en:'Non-life actuarial science'}, tag:{zh:'课程',en:'Course'}, terms:'精算 保险 损失模型 概率 贝叶斯 免赔额 统计 信度 actuarial insurance probability credibility Bayesian', desc:{zh:'图解、公式与逐步习题',en:'Visual explanations, formulas and worked exercises'},image:'/home/art/study.webp' });
  // The remaining eight courses and four-week pathway are public Learn entry points. Their interior language
  // is shared: native Home clicks carry the selected language across the subdomain.
  for (const [route, zh, en, descZh, descEn, terms, tagZh='课程', tagEn='Course'] of [
    ["excel","商业分析 Excel","Excel for commercial analysis","表格与经营分析","Spreadsheets and commercial analysis","电子表格 数据透视表 公式 工作簿 spreadsheet pivot table workbook formulas"],
    ["sql","SQL 经营分析实战","SQL for business analysis","数据查询与对账","Querying and reconciling data","数据库 查询 联表 连接 聚合 database queries JOIN SQLite"],
    ["python","Python 经营分析实战","Python for business analysis","可复现的分析流程","Reproducible analytical workflows","编程 数据清洗 数据分析 pandas programming analytics data cleaning"],
    ["power-bi","Power BI 经营分析实战","Power BI for business analysis","数据模型、DAX 与报告","Data models, DAX and reports","PowerBI 商业智能 看板 仪表板 可视化 dashboard business intelligence data visualization"],
    ["project-management","海外项目管理实战","Managing an overseas rollout","计划、交付与风险","Planning, delivery and risk","项目管理 海外项目 甘特图 预算 供应商 project management Gantt WBS budget"],
    ["market-entry","东南亚市场进入：证据实验室","Southeast Asian market entry: evidence lab","真实数据与清晰标注的假设","An evidence lab with real data and clearly marked assumptions","市场进入 海外市场 东南亚 ASEAN financial model market research working capital 风险 财务模型"],
    ["english","自然英语","English in practice","对话与职场表达","Conversation and workplace communication","英语 英文 口语 听力 面试 English speaking listening language"],
    ["japanese","日语入门","Japanese foundations","假名、语法与会话","Kana, grammar and conversation","日语 日文 日本語 五十音 JLPT ひらがな katakana hiragana Japanese language"],
    ["career-roadmap","四周求职技能路线","Four weeks towards commercial competence","四周求职学习与实践计划","Four weeks of career-oriented study and practice","四周 学习路线 求职路线 学习计划 职业技能 roadmap four-week career skills study plan","路线","Roadmap"]
  ]) {
    projects.push({path:'https://learn.light-year.space/'+route+'/',title:{zh,en},
      tag:{zh:tagZh,en:tagEn},desc:{zh:descZh,en:descEn},terms,image:'/home/art/study.webp'});
  }
  projects.push({path:root.lang === 'en' ? '/about/' : '/zh/about/',title:{zh:'关于我',en:'About me'},tag:{zh:'光年',en:'Light-year'},terms:'Isaac 光年 About',desc:{zh:'从好奇心开始',en:'A name made of curiosity'},image:'/home/art/dawn.webp'});
  projects.push({path:'https://journal.light-year.space/blog/observations/', title:{zh:'社会观察',en:'Social observations'},tag:{zh:'专栏',en:'Series'},terms:'时事 新闻 社会 经济 制度 城市 governance society news',desc:{zh:'对当代社会与制度的观察',en:'Reflections on contemporary society and institutions'},image:'/home/art/train.webp'});
  projects.push({path:'https://journal.light-year.space/blog/fusheng/',title:{zh:'浮生录——盛世长歌',en:'Chronicle of Mortal Lives'},tag:{zh:'专栏',en:'Series'},terms:'中国 历史 1900 普通人 文学 China history literature',desc:{zh:'自1900年开始的中国历史长歌',en:'A historical and literary chronicle of China since 1900'},image:'/home/art/dawn.webp'});
  let entries = original;

  function articleHref(path) {
    return ['light-year.space','www.light-year.space'].includes(location.hostname) && /^\/(20\d\d\/|second-page\/)/.test(path)
      ? 'https://journal.light-year.space' + path : path;
  }

  function editionHref(item) {
    return articleHref(english && item.enPath ? item.enPath : item.path);
  }

  function updateResults() {
    const query = input.value.toLowerCase().trim().split(/\s+/);
    const filtered = [...entries, ...projects].filter(item => {
      const haystack = [
        item.title.zh, item.title.en, item.desc.zh, item.desc.en, item.tag.zh,
        item.tag.en, item.date, item.path, item.terms
      ].join(' ').toLowerCase();
      return query.every(token => haystack.includes(token));
    });
    $('#summary').textContent = filtered.length
      ? (english ? filtered.length + (filtered.length === 1 ? ' result' : ' results') : '共 ' + filtered.length + ' 项')
      : (english ? 'No results. Try a different word.' : '没有匹配内容，试试其他关键词。');
    const matches = document.createDocumentFragment();
    for (const item of filtered) {
      const link = document.createElement('a');
      link.href = editionHref(item);
      if (item.external) {
        link.target = '_blank';
        link.rel = 'noopener noreferrer';
      }
      const img = document.createElement('img');
      img.src = item.image;
      img.alt = '';
      const name = document.createElement('span');
      name.textContent = localized(item.title);
      const meta = document.createElement('small');
      meta.textContent = [localized(item.tag), item.date].filter(Boolean).join(' · ');
      name.append(meta);
      link.append(img, name);
      matches.append(link);
    }
    results.replaceChildren(matches);
    results.scrollTop = 0;
  }

  function find() {
    menu(false);
    input.value = '';
    updateResults();
    dialog.showModal();
    input.focus();
  }

  $('#open-search').addEventListener('click', find);
  $('#dismiss').addEventListener('click', () => dialog.close());
  input.addEventListener('input', updateResults);
  input.addEventListener('keydown', e => {
    if (e.isComposing) return;
    if (e.key === "Escape") {
      e.preventDefault();
      dialog.close();
      return;
    }
    if (e.key === 'Enter') $('a', results)?.click();
    if (e.key === 'ArrowDown' && results.firstElementChild) {
      e.preventDefault();
      results.firstElementChild.focus();
    }
  });
  results.addEventListener('click', e => {
    if (e.target.closest('a')) dialog.close();
  });
  results.addEventListener('keydown', e => {
    const selected = e.target.closest('a');
    if (!selected || !['ArrowDown','ArrowUp'].includes(e.key)) return;
    e.preventDefault();
    const next = e.key === 'ArrowDown' ? selected.nextElementSibling : selected.previousElementSibling;
    (next || input).focus();
  });
  dialog.addEventListener('click', e => {
    if (e.target !== dialog) return;
    const bounds = dialog.getBoundingClientRect();
    if (e.clientX < bounds.left || e.clientX > bounds.right ||
        e.clientY < bounds.top || e.clientY > bounds.bottom) dialog.close();
  });
  document.addEventListener('keydown', e => {
    if ($('dialog[open]') || e.isComposing || e.defaultPrevented) return;
    if (e.key === 'Escape' && header.classList.contains('nav-open')) {
      menu(false);
      toggle.focus({preventScroll:true});
    }
    if (e.key === '/' && !e.altKey && !e.ctrlKey && !e.metaKey) {
      e.preventDefault();
      find();
    }
  });

  // Never inject feed HTML. Only permit site-local links, including in local previews.
  function localPath(raw) {
    if (!raw) return null;
    const url = new URL(raw, location.href);
    if (!['http:', 'https:'].includes(url.protocol)) return null;
    if (url.origin !== location.origin &&
        !['www.light-year.space', 'light-year.space', 'journal.light-year.space'].includes(url.hostname)) return null;
    if (url.pathname.startsWith('//')) return null;
    return url.pathname;
  }

  async function readFeed() {
    if (!['http:', 'https:'].includes(location.protocol)) return;
    try {
      const response = await fetch('/atom.xml', {cache:'no-cache'});
      if (!response.ok) return;
      const xml = new DOMParser().parseFromString(await response.text(), 'application/xml');
      if ($('parsererror', xml)) return;
      const catalog = new Map(original.map(item => [item.path, item]));
      const byTime = new Map();
      for (const entry of $$('entry', xml)) {
        const defaultLink = $('link:not([hreflang])', entry);
        const raw = defaultLink?.getAttribute('href');
        const path = localPath(raw);
        const title = $('title', entry)?.textContent?.trim();
        const published = Date.parse($('published', entry)?.textContent);
        if (!path || !title || !Number.isFinite(published)) continue;
        byTime.set(path, published);
        const field = name => entry.getElementsByTagNameNS('https://light-year.space/ns/editorial',name)[0]?.textContent;
        const altLink = $('link[rel="alternate"][hreflang="en"]', entry);
        const candidate = localPath(altLink?.getAttribute('href'));
        // Only the exact translated edition of this same article can replace its URL.
        const enPath = candidate === path + 'en/' ? candidate : null;
        const titleEn = enPath && field('titleEn')?.trim();
        const sourceDate = field('sourceDate');
        const date = /^\d{4}-\d{2}-\d{2}$/.test(sourceDate || '') ? sourceDate : new Date(published + 8 * 3600000).toISOString().slice(0, 10);
        const tag = $('category', entry)?.getAttribute('term');
        const content = $('content,summary', entry)?.textContent || '';
        const terms = content.replace(/<[^>]*>/g, ' ').replace(/\s+/g, ' ').trim();
        const caption = terms.slice(0, 80).trim() + (terms.length > 80 ? '…' : '');
        const known = catalog.get(path);
        const cover = field('cover');
        const safeCover = /^\/(?:home\/art|blog\/media)\/[a-zA-Z0-9_-]+\.webp$/.test(cover || '') ? cover : null;
        const tags = {Study:['学习方法','Learning'], Technology:['科技','Technology'], Economics:['经济','Economics'], Culture:['文化','Culture'], Society:['社会','Society'], Languages:['语言','Languages'], History:['历史','History'], Projects:['项目','Projects'], journal:['生活随笔','Journal']};
        const pair = tags[tag];
        const tagText = pair ? {zh:pair[0], en:pair[1]} : {zh:tag || '随笔', en:tag || 'Journal'};
        const fallback = original[(catalog.size + 3) % original.length];
        catalog.set(path, {
          path, enPath, series:field('series') || null, title:{zh:title, en:titleEn || known?.title.en || title}, date, terms,
          image: safeCover || known?.image || fallback.image,
          tag: known?.tag || (sourceDate ? {zh:tagText.zh+' · 回顾', en:tagText.en+' · Retrospective'} : tagText),
          desc: {zh:field('summaryZh') || known?.desc.zh || caption, en:$('summary',entry)?.textContent || known?.desc.en || caption}
        });
      }
      entries = Array.from(catalog.values()).sort((a,b) => b.date.localeCompare(a.date) || (byTime.get(b.path) || 0) - (byTime.get(a.path) || 0));
      if (dialog.open) updateResults();
    } catch { /* The pre-rendered links remain usable while offline. */ }
  }

  if (!matchMedia('(prefers-reduced-motion: reduce)').matches) {
    const sky = $('.sky');
    for (let i = 0; i < 35; i++) {
      const star = document.createElement('i');
      star.style.left = (i * 37.178 % 100) + '%';
      star.style.top = (i * 7.337 % 49) + '%';
      star.style.animationDelay = -(i * 5.831 % 12) + 's';
      sky.append(star);
    }
  }

  english = document.documentElement.lang === 'en';
  setLanguage(english);
  addEventListener('pageshow', event => {
    if (event.persisted) {
      setLanguage(document.documentElement.lang === 'en');
      scheduleNav();
    }
  });
  $('#year').textContent = new Date().getFullYear();
  root.classList.add('enhanced');
  updateNav();
  readFeed();
})();
