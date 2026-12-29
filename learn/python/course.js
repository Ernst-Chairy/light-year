(() => {
  'use strict';
  for (const button of document.querySelectorAll('.copy-sql')) {
    button.addEventListener('click', async () => {
      const details=button.closest('details'), notice=details.querySelector('.copy-feedback');
      const query=details.querySelector('pre code').textContent;
      const en=document.documentElement.lang==='en';
      try {
        await navigator.clipboard.writeText(query);
        notice.textContent=en?'Copied. Paste into your local Python session.':'已复制，可粘贴到本地 Python 环境。';
        notice.dataset.state='copied';
      } catch {
        notice.textContent=en?'Clipboard unavailable. Select and copy the query manually.':'剪贴板不可用，请手动选中并复制查询。';
        notice.dataset.state='manual';
      }
    });
  }
  document.getElementById('language').addEventListener('click',()=>{
    for(const notice of document.querySelectorAll('.copy-feedback')){notice.textContent='';delete notice.dataset.state;}
  });
})();
