# Light-Year 静态博客维护指南

网站由 GitHub Pages 直接发布，不需要 Hexo、Node.js、Netlify 或数据库参与正常访问。文章原文使用 HTML 片段保存；中英界面切换不会翻译或修改文章原文。

## 编辑或发布

1. 在 `blog/content/` 中编辑现有文章或新增 HTML 片段。不要包含完整 HTML 文档、脚本或私密数据。
2. 在 `blog/posts.json` 的 `posts` 添加或编辑记录，保留稳定 `url`、`published` 和实际 `updated`。日期格式：`YYYY-MM-DD`；时间使用 ISO 8601 UTC。标题、标签、封面、语言、双语摘要均在这里维护。
3. 执行 `python scripts/build_blog.py` 生成文章、列表、归档、标签和 `atom.xml`。
4. 执行 `python scripts/test_blog.py` 检查生成文件与链接。浏览器测试可运行 `python scripts/test_blog_browser.py`（需要 Playwright Chromium）。
5. 开分支、检查生成差异并提交源文件和静态输出，经测试后合并，由 GitHub Pages 自动发布。

不要手动编辑生成的文章页面，也不要把旧 Hexo 源项目整站部署覆盖本仓库。历史的 Hello World 为当时的建站示例，保留原文但不代表当前的部署方法。

## URLs / compatibility

Original article permalinks, dates, tags, archives and Atom entry IDs stay stable. Existing legacy asset URLs are retained, but the new templates do not load the old theme. The blog source and generated pages are both public. Avoid adding any private notes or records to this public repository.
