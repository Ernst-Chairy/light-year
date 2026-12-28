# Light-year Space 首页维护

这个仓库存放 GitHub Pages 直接发布的静态文件。根目录的 `index.html` 是双语主页，`blog/index.html` 是保留的 Hexo 文章列表。原来的文章、标签、归档、订阅和太阳系百科继续使用原路径。

## 修改文案与图片

- 在根目录 `index.html` 编辑中文文案。对应的英文写在同一元素的 `data-en` 属性里。按钮的无障碍名称使用 `aria-label` 和 `data-label-en`。
- 在 `home/home.css` 调整布局，在 `home/home.js` 调整语言、导航和搜索。图片在 `home/art/`。标题字体为 Cormorant，许可见 `home/type/OFL.txt`。
- 首页读取 `/atom.xml`，按北京时间显示最近三篇文章，并使用订阅中的正文建立本地搜索。原始四篇文章也能在订阅读取失败时访问。新文章默认采用订阅里的原文标题、摘要和轮换封面。若要指定双语摘要或封面，可在 `home/home.js` 的 `original` 列表中按现有条目补充。完整历史文章可从 `/archives/` 查看。

## 互动探索

三个子页使用原生 HTML、CSS 和 JavaScript，可直接在静态服务器上运行。页面入口在首页 `#explore`，搜索索引读取入口卡片。每个子页有自己的 `index.html`、`style.css` 和 `app.js`。共享导航样式、双语切换和星旅护照在 `lab/shared.css`、`lab/shared.js`，插画在 `lab/art/`。

- `/orrery/` 支持拖动、播放、切换比例和日期。选择三颗不同的行星即可获得印章。`lab/orbits.js` 使用 JPL 的近似轨道根数，日期限 1800–2050 年。与明信片之间传递的参数为 `planet` 和 `date`，例如 `/orrery/?planet=3&date=2027-07-01` 表示火星。
- `/harbor/` 是十二回合的虚构经营游戏。可在 `harbor/game.js` 中调整事件、税率、建设成本与结局条件。第 3 年结束时获得印章。恢复存档时会重新计算每个回合，修改游戏规则后要检查旧存档是否兼容。
- `/postcards/` 可生成 1500 × 1120 的 PNG。盖章即可获得印章。集齐三枚可解锁天文台卡面。明信片正文和署名只在当前页面处理，不发送或保存到服务器。
- 站点使用浏览器的本地存储，键名为 `light-year.language`、`light-year.passport.v1`、`light-year.orrery.v1` 和 `light-year.harbor.v1`。不会在不同浏览器或设备间同步。清除站点数据会重置进度。

## 继续用 Hexo 写文章

直接从另一个 Hexo 源目录执行整站部署，可能会把自定义首页覆盖掉。更新时可采用以下流程。

1. 在本地 Hexo 源目录生成静态文件，通常运行 `npx hexo generate`，得到 `public/`。
2. 在单独的发布仓库副本中，先拉取 `main` 的最新提交。把更新的文章目录、资源、`archives/`、`tags/` 和 `atom.xml` 从生成目录同步到发布仓库。保留仓库根目录的 `index.html`、`home/`、`lab/`、`orrery/`、`harbor/`、`postcards/`、`universe/` 和 `CNAME`。如果删除过文章，一并检查归档、订阅和主页预设的文章链接。
3. 需要更新旧博客列表时，把生成的 `public/index.html` 复制到发布仓库的 `blog/index.html`，检查页面中的分享地址、分页与站内链接。网站使用根路径，`CNAME` 保持为 `www.light-year.space`。
4. 从发布仓库根目录运行 `python -m http.server 8000`，打开 [本地首页](http://localhost:8000/) 预览。检查两种语言、站内搜索、最新文章、旧博客和项目链接。确认 Git 差异后再提交更新。

## 恢复旧首页

可在 Git 历史中找到加入双语主页之前的版本，只恢复根目录的 `index.html` 并创建新提交。后续新增的文章和其他文件可以保留。
