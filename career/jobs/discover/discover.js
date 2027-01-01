/* Public, ephemeral keyword composer. No network, analytics, storage or external query URLs. */
(() => {
  'use strict';
  const byId = id => document.getElementById(id);
  const language = byId('query-language'), term = byId('query-term');
  const options = [term, byId('query-cohort'), byId('query-sector'), byId('query-location')];
  const output = byId('query-result'), status = byId('query-status');
  const copy = byId('query-copy'), reset = byId('query-reset');
  const zh = () => document.documentElement.lang.startsWith('zh');
  const message = {
    copied: ['已复制。到招聘渠道搜索框逐条粘贴。','Copied. Paste it into the recruitment search box.'],
    manual: ['无法自动复制，已选中文本，请手动复制。','Automatic copying is unavailable. The text is selected; copy it manually.']
  };
  let feedback = '';
  function render() {
    const key = language.value === 'zh' ? 'keywordZh' : 'keywordEn';
    output.value = options.map(el => el.selectedOptions[0].dataset[key] || '').filter(Boolean).join(' ');
    feedback = '';
    status.textContent = '';
  }
  function announce(key) {
    feedback=key; status.textContent=message[key][zh()?0:1];
  }
  language.value = zh() ? 'zh' : 'en';
  for (const field of [language,...options]) field.addEventListener('change',render);
  copy.addEventListener('click', async () => {
    const text=output.value;
    try {
      await navigator.clipboard.writeText(text);
      if (output.value === text) announce('copied');
    } catch {
      output.focus(); output.select(); output.setSelectionRange(0,output.value.length); announce('manual');
    }
  });
  reset.addEventListener('click', () => {
    for (const field of options) field.selectedIndex=0;
    language.value=zh()?'zh':'en';
    render(); term.focus();
  });
  new MutationObserver(() => {
    if (feedback) status.textContent=message[feedback][zh()?0:1];
  }).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
  render();
})();
