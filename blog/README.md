# Light-Year 静态博客维护指南

网站由 GitHub Pages 直接发布，不需要 Hexo、Node.js、Netlify 或数据库参与正常访问。文章原文使用 HTML 片段保存；中英界面切换不会翻译或修改文章原文。文章列表采用搜索框内嵌标签、阅读顺序切换；旧分类与日期归档地址仍可访问，但界面不再提供独立归档栏目。

## 编辑或发布

每次开工前确认本地工作区整洁（`git status --short`），再同步最新主分支（`git pull --ff-only`）。如已有未提交的写作，请先妥善保存，不要用拉取或覆盖来解决冲突。

1. 在 `blog/content/` 中编辑现有文章或新增 HTML 片段。不要包含完整 HTML 文档、脚本或私密数据。
2. 在 `blog/posts.json` 的 `posts` 添加或编辑记录，保留稳定 `url`、`published` 和实际 `updated`。日期格式：`YYYY-MM-DD`；时间使用 ISO 8601 UTC。标题、标签、封面、语言、双语摘要均在这里维护。
3. 执行 `python scripts/build_blog.py` 生成文章、列表、归档、标签和 `atom.xml`。同一个已发布普通博客目录会在构建时同步 `index.html`、`zh/index.html` 中现有「光年手记」的最新三篇文章；社会观察和浮生录不会进入这三篇。无需手工更新主页，也不等待浏览器加载 RSS 才换文章。
4. 执行 `python scripts/test_blog.py` 检查生成文件与链接。浏览器测试可运行 `python scripts/test_blog_browser.py`（需要 Playwright Chromium）。
5. 使用自己的发布分支，运行上述生成与检查；执行 `git diff -- index.html zh/index.html`，若有差异，确认仅「光年手记」的 `id="posts"` 文章区变化，不修改主页其余部分。按 `git status --short` 逐项暂存实际修改的博客源文件及生成输出（`blog/`、受影响的年月日文章路径、`atom.xml`、必要的归档/标签等）。若两份主页确有生成差异，同时 `git add index.html zh/index.html`；若无变化，无需暂存主页。不要使用 `git add .`，以免将无关改动或私人文件纳入提交。经测试、审核后合并，由 GitHub Pages 自动发布。

不要手动编辑生成的文章页面，也不要把旧 Hexo 源项目整站部署覆盖本仓库。历史的 Hello World 为当时的建站示例，保留原文但不代表当前的部署方法。

## URLs / compatibility

Original article permalinks, dates, tags, archives and Atom entry IDs stay stable. Existing legacy asset URLs are retained, but the new templates do not load the old theme. The blog source and generated pages are both public. Avoid adding any private notes or records to this public repository.

## 长期专题 / Long-running series

专题目录由生成器管理：`/blog/observations/`（社会观察）和 `/blog/fusheng/`（浮生录——盛世长歌）。正式访问使用 `https://journal.light-year.space` 下的这两个路径。新文章在 `posts.json` 使用普通文章字段，再加入 `"series":"observations"` 或 `"series":"fusheng"`；只出现在所属专题与站点全局 Atom 订阅中；普通博客只收录未设置 series 的文章，标签、搜索、前后篇也按所属栏目独立。历史项目使用正整数 `volume`、`chapter` 依次排列卷与章，并用 `historical_period` 标记历史时期（例如 `"1900–1901"`）；`date`、`published`、URL 年月日仍应是真实刊发日期，不用历史年份回填，也不要把历史时期当作旧日笔记的 `source_date`。

- 社会观察：可通过 `"evidence_cutoff":"YYYY-MM-DD"` 标记查证截止日期。时事与社会分析，优先核实一手资料、明确事情发生日与刊发日，区分事实、推断及未解决的问题，引用可查的具体来源；必要时写入更正并更新 `updated`。
- 浮生录——盛世长歌：从1900年开始，以历史小说呈现制度变迁、时代气象与人物的命运。每章的尺度由人物、故事弧线和史实决定，可以聚焦一次交谈、一个抉择，也可以承载较长的历史变迁；不要机械地按一日或一年分章，不按年流水账。不设固定字数或写作耗时；重视思想、理想、责任与权力限制。可以写真实历史人物及虚构人物，注明历史小说体裁和虚构范围，史实引用与文学想象分开，文末提供相关史料及必要说明；不伪造史料、真实引文或私人记录。不得为了更新频率牺牲核实与文笔。

每次新增内容先同步最新主分支，避免与其他更新覆盖，运行生成器和测试后将源文、目录与生成结果一同提交。

正文阅读工具由博客模板与浏览器脚本自动提供：目录、字号、阅读进度在本机工作，不采集阅读数据；文章可添加相关插图、明确标注数据口径与假设的图解、可键盘操作的交互。插图保存在公开的 `blog/media/`，在目录记录 `cover_caption_zh` / `cover_caption_en` 区分档案照片与原创 AI 插画。


## 《浮生录》卷章与自动目录

每个卷先拥有一篇正常的目录文章，既可以在博客搜索，也会在浮生录页面上方的“按卷阅读”区域展示。卷目录不是章节，不占章节编号、不会进入上一章/下一章阅读顺序。未来卷和章的顺序均按数字排序；可选的独立楔子排在第一章前；每卷可以重新从第一章编号。普通章号由历史场景顺序推导，允许在任意已刊章节之间插入。

- **新章节（示例）**：除了正常文章字段，设置 `"series":"fusheng", "volume":1, "chapter":2, "story_order":"1900-01-24:01", "historical_period":"1900年1月24日"`。历史时期允许年、月、日、跨年或明确的时期描述；不要当成发布日。中英摘要应简要交代情境，不泄露结局。`story_order` 为故事场景的历史日期加同日序号，非发布日期。同一卷插入新章后先执行 `python scripts/resequence_fusheng.py --at <实际ISO-8601时间含时区>`，然后重新生成博客；脚本只修改正文章首编号、章号前缀和实际修订时间，保留其他正文、永久链接与首次发布日期。
- **新卷（示例）**：新建 `blog/content/fusheng-volume-02.html` 作为卷序短文，新增普通文章元数据并设置 `"series":"fusheng", "volume":2, "volume_index":true, "volume_title":"本卷名称"`。不要添加 `chapter`。标题、URL、封面、实际 `date`、`published`、`updated` 仍与普通文章一致；已刊卷的永久地址不能因新增章节改变。
- 生成器确保卷号、普通章号是正整数；独立楔子可用 `"chapter":0,"prologue":true` 排在卷内第一章之前，显示为“楔子”而不计入已刊正文的章数，拒绝重复目录、重复卷内章号、无所属目录的章节和未注明历史时期的章节。
- 目录正文（编号、标题、历史时间、摘要及章节链接）从已刊文章元数据自动生成。无需复制手写链接或手动改目录文件。目录来源 `updated` 记录卷序最近实际修改的时间；生成页面的“目录更新”和 Atom `updated` 自动取卷序刊发/更新和本卷各章刊发/更新中的真实最晚时间。
- 每次计划检查时先阅读最新主分支、现有目录、相邻章节及其史料。根据故事自然推进，先研究事实，再写作、核对时间与人物关系、编辑文字。不得为更新频率、日期跨度或篇幅赶工；先深入描写当下人物、事件和制度，真正写成熟再刊发。独立标明虚构人物、对白、复合场景，史实可查；不引用私密原始记录、也不以未经证实的内心描写冒充史实。
- 当章与目录是同一次变更：新增或修改章源文件和元数据后运行 `python scripts/build_blog.py`，提交所有生成结果（章节、卷目录、浮生录列表、主博客、Atom 及相关导航等），并执行 `python scripts/test_blog.py` 与浏览器回归测试。确保同一提交、同一版本发布，逐章生成，无需额外的目录维护任务。

- 仅在确有必要、明确暂停旧稿时可设置 `"revision_pending":true` 暂时退出目录、正文导航及 Atom；原文章源文与永久地址保留、直接访问显示旧稿说明。待历史进程抵达后重新编辑并启用，确保新章号唯一。
- 文学阅读专用样式 `blog/fusheng.css` 使用低饱和米白/灰色文字、完整显示3:2封面，不影响其他栏目。
- 已刊人物、设定与真实历史时间线可查阅 [叙事索引](FUSHENG_NOTES.md)。更新时只记录已刊内容，不写入预先泄露结局的剧透。

### 独立中英文正文 / Full bilingual editions

AI 编辑创作的所有已刊文章均须有完整中文与英文正文（不只是摘要或界面）。英文应当独立润色，历史人物、事实、数据、来源和文学情节保持一致。英文源文件放在 `blog/content/en/`，原始文章条目增加 `translations.en.title`、`translations.en.source`，历史章节同时设置 `translations.en.historical_period`；卷目录设置 `volume_title_en`。生成器保留中文永久地址和 Atom ID，并生成独立的 `/en/` 地址、语言切换链接及 hreflang；搜索覆盖两种语言。原作者四篇文章及历史页面保留原文，不强制翻译。后续新增 AI 稿件须同步提供双语全文，目录跟随新章自动生成。日语正文逐步引入，在达到自然表达和事实核验标准前不标称已支持日语。

Editor-authored articles must carry complete, independently edited Chinese and English texts. Preserve the author's own original articles. A separately crafted Japanese edition is a future expansion, not a current capability.
