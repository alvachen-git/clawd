# TOOLS.md - Local Notes

Skills define *how* tools work. This file is for *your* specifics — the stuff that's unique to your setup.

## What Goes Here

Things like:
- Camera names and locations
- SSH hosts and aliases  
- Preferred voices for TTS
- Speaker/room names
- Device nicknames
- Anything environment-specific

## Examples

```markdown
### Cameras
- living-room → Main area, 180° wide angle
- front-door → Entrance, motion-triggered

### SSH
- home-server → 192.168.1.100, user: admin

### TTS
- Preferred voice: "Nova" (warm, slightly British)
- Default speaker: Kitchen HomePod

### Mac 屏幕解锁密码
- **密码:** 08140919 ✅ (刚才验证成功)
- 用于屏幕截图解锁

### Codex CLI
- 代理端口: 7897 (Clash Verge)
- 运行命令:
  ```bash
  HTTP_PROXY=http://127.0.0.1:7897 HTTPS_PROXY=http://127.0.0.1:7897 codex "你的指令"
  ```
- 注意: 需要设置代理环境变量才能连接 OpenAI API

### Scrapling (网页爬虫)
- 虚拟环境: `~/venv/scrapling/`
- 激活命令: `source ~/venv/scrapling/bin/activate`
- 使用方法:
  ```python
  from scrapling.fetchers import Fetcher
  p = Fetcher.get('https://example.com', verify=False)
  print(p.css('h1::text').get())
  ```
- 特点: 自适应解析、反爬绕过、代理轮换
```

## Why Separate?

Skills are shared. Your setup is yours. Keeping them apart means you can update skills without losing your notes, and share skills without leaking your infrastructure.

---

Add whatever helps you do your job. This is your cheat sheet.

### scrapling（网页爬虫 + Playwright）
- 虚拟环境: `~/venv/scrapling/`
- 激活: `source ~/venv/scrapling/bin/activate`
- Python 路径: `/Users/alvachen/venv/scrapling/lib/python3.14/site-packages`
- 关键类: `Fetcher` (HTTP), `DynamicFetcher` (Playwright浏览器自动化)
- 注意: Playwright 浏览器不走系统代理，需要单独配置 proxy 参数
