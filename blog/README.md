# Light-Year 静态博客维护指南

网站由 GitHub Pages 直接发布，不需要 Hexo、Node.js、Netlify 或数据库参与正常访问。文章原文使用 HTML 片段保存；中英界面切换不会翻译或修改文章原文。文章列表采用搜索框内嵌标签、阅读顺序切换；旧分类与日期归档地址仍可访问，但界面不再提供独立归档栏目。

## 编辑或发布

1. 在 `blog/content/` 中编辑现有文章或新增 HTML 片段。不要包含完整 HTML 文档、脚本或私密数据。
2. 在 `blog/posts.json` 的 `posts` 添加或编辑记录，保留稳定 `url`、`published` 和实际 `updated`。日期格式：`YYYY-MM-DD`；时间使用 ISO 8601 UTC。标题、标签、封面、语言、双语摘要均在这里维护。
3. 执行 `python scripts/build_blog.py` 生成文章、列表、归档、标签和 `atom.xml`。
4. 执行 `python scripts/test_blog.py` 检查生成文件与链接。浏览器测试可运行 `python scripts/test_blog_browser.py`（需要 Playwright Chromium）。
5. 开分支、检查生成差异并提交源文件和静态输出，经测试后合并，由 GitHub Pages 自动发布。

不要手动编辑生成的文章页面，也不要把旧 Hexo 源项目整站部署覆盖本仓库。历史的 Hello World 为当时的建站示例，保留原文但不代表当前的部署方法。

## URLs / compatibility

Original article permalinks, dates, tags, archives and Atom entry IDs stay stable. Existing legacy asset URLs are retained, but the new templates do not load the old theme. The blog source and generated pages are both public. Avoid adding any private notes or records to this public repository.

## 长期专题 / Long-running series

专题目录由生成器管理：`/blog/observations/`（社会观察）和 `/blog/fusheng/`（浮生录——盛世长歌）。正式访问使用 `https://journal.light-year.space` 下的这两个路径。新文章在 `posts.json` 使用普通文章字段，再加入 `"series":"observations"` 或 `"series":"fusheng"`；自动出现在主日志、专题及 Atom 订阅中。历史项目使用整数 `chapter` 排列章节，并用 `historical_period` 标记历史时期（例如 `"1900–1901"`）；`date`、`published`、URL 年月日仍应是真实刊发日期，不用历史年份回填，也不要把历史时期当作旧日笔记的 `source_date`。

- 社会观察：可通过 `"evidence_cutoff":"YYYY-MM-DD"` 标记查证截止日期。时事与社会分析，优先核实一手资料、明确事情发生日与刊发日，区分事实、推断及未解决的问题，引用可查的具体来源；必要时写入更正并更新 `updated`。
- 浮生录——盛世长歌：从1900年开始，以历史小说呈现制度变迁、时代气象与人物的命运。每章聚焦一日、一场交谈、一项制度或一个具体抉择，不按年流水账；重视思想、理想、责任与权力限制。可以写真实历史人物及虚构人物，注明历史小说体裁和虚构范围，史实引用与文学想象分开，文末提供相关史料及必要说明；不伪造史料、真实引文或私人记录。不得为了更新频率牺牲核实与文笔。

每次新增内容先同步最新主分支，避免与其他更新覆盖，运行生成器和测试后将源文、目录与生成结果一同提交。

正文阅读工具由博客模板与浏览器脚本自动提供：目录、字号、阅读进度在本机工作，不采集阅读数据；文章可添加相关插图、明确标注数据口径与假设的图解、可键盘操作的交互。插图保存在公开的 `blog/media/`，在目录记录 `cover_caption_zh` / `cover_caption_en` 区分档案照片与原创 AI 插画。
