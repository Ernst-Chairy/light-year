<div align="center">

<img src="home/star.svg" alt="" width="64">

# ✦ Light-Year Space

**All in Universe · 光年之境**

*希望有一天，我也能像光一样走得那么远。*
*I hope one day I can travel as far as light.*

<img src="home/art/light-year.webp" alt="Night sky over a distant landscape" width="100%">

[进入光年空间 · Visit the portal](https://www.light-year.space/) · [关于 · About](https://www.light-year.space/about/)

</div>

这里是一座不断生长的个人数字空间：记录所学、探索未知，也把一次次好奇变成可以亲手打开的作品。
A small corner of the universe for learning, writing, and building things out of curiosity.

## 🌌 星图 · Destinations

| Space | What you'll find |
| --- | --- |
| [光年日志 · Journal](https://journal.light-year.space/) | 保留原文的博客、公开回顾文章、关键词与时间分类筛选 |
| [互动探索 · Explore](https://explore.light-year.space/) | 太阳系轨道仪、雾港纪事、星际明信片 |
| [个人项目 · Projects](https://projects.light-year.space/) | 科学和历史主题的长期创作 |
| [学习空间 · Learn](https://learn.light-year.space/) | 非寿险精算学习模块、原创练习、计算工具与本地进度 |
| [太阳系与航天百科 · Solar Atlas](https://universe.light-year.space/) | 行星、民用运载火箭、探测任务和未来定居设想 |
| [Victoria Epoch](https://epoch.light-year.space/) | 1789–1939 双语历史纪事与制度分析；独立于可玩的 Mod |

每个子域名保留自己的地址，由 Cloudflare Worker 路由到同一个 GitHub Pages 静态站点。旧的文章、归档及项目 URL 继续保留。

## 🛠 本地开发 · Local development

无需 Node 构建、Hexo 或付费服务即可预览现有静态页面（浏览器测试与 Worker 测试另见下方）。

```sh
python -m http.server 8000
```

打开 [localhost:8000](http://localhost:8000/)；本地测试各集合可直接使用 `/blog/`、`/explore/`、`/projects/`、`/learn/`、`/universe/`、`/epoch/` 与 `/about/`。

更新日志文章时，编辑 `blog/content/` 和 `blog/posts.json`，再生成并检查：

```sh
python scripts/build_blog.py
python scripts/test_blog.py
node infra/subdomain-router.test.mjs
```

浏览器验证：`python -m pip install playwright`、`python -m playwright install chromium`、`python scripts/test_blog_browser.py`。

GitHub Pages 直接发布静态文件，Cloudflare 处理 DNS 与六个已验证的独立访问域名。生产变更须先通过测试，保留版本及回滚路径；不要用旧 Hexo 构建输出覆盖仓库。个人隐私信息、凭据和 API Token 不进入公开仓库。浏览器本地进度与语言偏好按来源隔离，并非跨子域名自动同步。

## 📖 维护文档 · Project notes

- [开发路线图](ROADMAP.md) · [网站架构](ARCHITECTURE.md) · [任务清单](TASKS.md)
- [更新记录](CHANGELOG.md) · [安全规则](SECURITY.md) · [子域名与运维](infra/SUBDOMAINS.md)
- [首页维护](home/README.md) · [博客编辑](blog/README.md)

---

*One small page today. One more light in the universe tomorrow.* ✦
