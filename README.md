# 网易云音乐自动签到

零依赖的 Python 脚本，每天自动完成网易云音乐移动端（type=0）和网页端（type=1）两种签到。默认通过 GitHub Actions 每天北京时间 08:30 左右运行，也可以本地手动运行。

## 配置（GitHub Actions）

1. 登录 [网易云音乐网页版](https://music.163.com/)。
2. 按 F12 打开开发者工具 → Network（网络）→ 刷新页面，点任意一个 `music.163.com` 的请求，在请求头里找到 `Cookie`，复制其中的 `MUSIC_U=...`（有 `__csrf=...` 也一起复制，用 `; ` 连接）。
3. 打开本仓库 → Settings → Secrets and variables → Actions → New repository secret：
   - Name：`NETEASE_COOKIE`
   - Secret：上一步复制的 Cookie
4. 打开 Actions 页，手动点一次 “网易云每日签到” → Run workflow 验证；之后每天自动运行。

> Cookie 等同于登录凭证，只放进 Secrets，不要写进代码、不要发给别人。Cookie 失效后（日志出现 code=301）重新获取并更新 Secret 即可。

## 本地运行

```bash
NETEASE_COOKIE='MUSIC_U=xxxx; __csrf=yyyy' python3 main.py
```

也可以只填 `MUSIC_U` 的值：`NETEASE_COOKIE='xxxx' python3 main.py`。

## 说明

- 返回 code=200 为签到成功，code=-2 为今天已签到，code=301 为 Cookie 失效。
- GitHub Actions 的定时任务可能延迟，偶尔也可能被平台跳过；介意的话可以本地用计划任务/cron 跑同一脚本。
- 本项目仅供个人学习使用，请遵守网易云音乐服务条款，账号风险自担。
