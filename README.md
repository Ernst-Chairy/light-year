# Light-Year Space
个人数字空间 / Personal digital space

正式站点：[light-year.space](https://light-year.space/)（现有 Pages 自定义域名为 `www.light-year.space`）。本仓库保存直接部署的静态文件，旧博客文章已迁移为不依赖 Hexo 的独立静态页面，历史 URL 保留。

- [开发路线图](ROADMAP.md)
- [架构与现状](ARCHITECTURE.md)
- [任务清单](TASKS.md)
- [更新记录](CHANGELOG.md)
- [安全规则](SECURITY.md)
- [现有首页维护方法](home/README.md)
- [独立博客维护方法](blog/README.md)

## 本地预览

从仓库根目录运行 `python -m http.server 8000`，打开 http://localhost:8000/。PR 中记录实际浏览器、语言切换、移动端、内部链接与部署检查。新增和编辑文章使用 `blog/content/`、`blog/posts.json` 与 `python scripts/build_blog.py`；不要以旧 Hexo 项目的完整输出覆盖此仓库。

## Working agreement

Keep changes small and testable. Check the current main branch, open PRs, Actions and the task list before starting; use one writer per feature, branch from the actual HEAD, and update the changelog with verified outcomes. Retain public post URLs and existing domain configuration. Private user records and credentials do not belong in this repository.
