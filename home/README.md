# Light-year Space 首页维护

这个仓库存放 GitHub Pages 直接发布的静态文件。根目录的 `index.html` 是双语主页，`blog/index.html` 是统一风格的独立静态博客列表。原来的文章、标签、归档、订阅和太阳系百科继续使用原路径。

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

## 维护博客（不再依赖 Hexo）

文章的正文存放在 `blog/content/`，元数据、日期、原始 URL 与双语摘要存放在 `blog/posts.json`。编辑这两处后运行 `python scripts/build_blog.py`，将新生成的 HTML、归档、标签及 Atom feed 与源文件一起提交。运行 `python scripts/test_blog.py` 和本地浏览器检查。不要用旧 Hexo 项目整站覆盖 main。

详细说明见 [博客维护指南](../blog/README.md)。

## 恢复旧首页

可在 Git 历史中找到加入双语主页之前的版本，只恢复根目录的 `index.html` 并创建新提交。后续新增的文章和其他文件可以保留。
