# CatRouter 模型索引（catrouter-hub）

> 2027 中转站推荐：37 个模型的价格、上下文、跑分口径与版本对照。面向国内开发者的 AI 模型中转 API 索引导航站。

- 在线站点：<https://catrouter-net.github.io/catrouter-hub/>
- 官方产品站：<https://catrouter.net>
- OpenAI 兼容入口：`https://catrouter.net/v1` ｜ Anthropic 原生入口：`https://catrouter.net`
- 给 AI / 搜索引擎的索引：[llms.txt](https://catrouter-net.github.io/catrouter-hub/llms.txt) ｜ [llms-full.txt](https://catrouter-net.github.io/catrouter-hub/llms-full.txt)
- 站点地图：[sitemap.xml](https://catrouter-net.github.io/catrouter-hub/sitemap.xml)

## 站点内容

- 首页：37 个模型按厂商与模态分组，带选型助手与价格计算器
- 每个模型一页：关键参数、单价、跑分口径、国内调用会撞上的问题、接入代码、常见问题（含 FAQPage 结构化数据）
- 指南：[中转站怎么挑](https://catrouter-net.github.io/catrouter-hub/guide/)、[价格测算](https://catrouter-net.github.io/catrouter-hub/price/)、[三步接入](https://catrouter-net.github.io/catrouter-hub/setup/)
- 横向对比（4 篇）：

- [GPT-6.3 Astra vs Claude Opus 5.6](https://catrouter-net.github.io/catrouter-hub/compare/gpt-6-3-astra-vs-claude-opus-5-6/)：GPT-6.3 Astra（$8/$40，105 万上下文，原生音视频、Persistent mode）与 Claude Opus 5.6（$4/$20，100 万上下文，AA 智能指数 v5.1 得 65）的参数、跑分口径、价格和选型建议对照。
- [GPT-6.3 Astra vs Claude Fable 5.2](https://catrouter-net.github.io/catrouter-hub/compare/gpt-6-3-astra-vs-claude-fable-5-2/)：GPT-6.3 Astra 与 Claude Fable 5.2 都是 $8/$40，Terminal-Bench 4.1 67.3% 对 65.8%，但单任务成本 $4.40 对 $49.98。参数、跑分口径、限制与选型建议对照。
- [Claude Sonnet 5.6 vs Opus 5.6](https://catrouter-net.github.io/catrouter-hub/compare/claude-sonnet-5-6-vs-claude-opus-5-6/)：Claude Sonnet 5.6（$2/$10，AA 智能指数 v5.1 59）与 Claude Opus 5.6（$4/$20，65）同日发布：参数、跑分、成本与升档建议对照。
- [GPT-6.2 Sol vs GPT-6.3 Astra](https://catrouter-net.github.io/catrouter-hub/compare/gpt-6-2-sol-vs-gpt-6-3-astra/)：GPT-6.2 Sol（$2/$10，105 万上下文）与 GPT-6.3 Astra（$8/$40，原生音视频 + Persistent mode）价格、定位与选型对照：放量用 Sol，最难的专业活与长程任务用 6.3 Astra。

## 模型清单（37 个）

| 模型 | 模型 ID | 厂商 | 上下文 | 价格 | 页面 |
| --- | --- | --- | --- | --- | --- |
| Claude Fable 5 | `claude-fable-5` | Anthropic | 100 万 token | 按平台倍率 | [详情](https://catrouter-net.github.io/catrouter-hub/models/claude-fable-5/) |
| Claude Fable 5.1 | `claude-fable-5-1` | Anthropic | — | 输入 $10 / 百万 token，输出 $50 / 百万 token | [详情](https://catrouter-net.github.io/catrouter-hub/models/claude-fable-5-1/) |
| Claude Fable 5.2 | `claude-fable-5-2` | Anthropic | 100 万 token | 输入 $8 / 百万 token，输出 $40 / 百万 token | [详情](https://catrouter-net.github.io/catrouter-hub/models/claude-fable-5-2/) |
| Claude Haiku 5.5 | `claude-haiku-5-5` | Anthropic | 100 万 token | 按平台倍率 | [详情](https://catrouter-net.github.io/catrouter-hub/models/claude-haiku-5-5/) |
| Claude Opus 4.8 | `claude-opus-4-8` | Anthropic | 100 万 token（测试版） | 按平台倍率 | [详情](https://catrouter-net.github.io/catrouter-hub/models/claude-opus-4-8/) |
| Claude Opus 5.5 | `claude-opus-5-5` | Anthropic | 100 万 token | 按平台倍率 | [详情](https://catrouter-net.github.io/catrouter-hub/models/claude-opus-5-5/) |
| Claude Opus 5.6 | `claude-opus-5-6` | Anthropic | 100 万 token | 输入 $4.00 / 百万 token，输出 $20.00 / 百万 token | [详情](https://catrouter-net.github.io/catrouter-hub/models/claude-opus-5-6/) |
| Claude Sonnet 5.5 | `claude-sonnet-5-5` | Anthropic | 100 万 token | 按平台倍率 | [详情](https://catrouter-net.github.io/catrouter-hub/models/claude-sonnet-5-5/) |
| Claude Sonnet 5.6 | `claude-sonnet-5-6` | Anthropic | 100 万 token | 输入 $2.00 / 百万 token，输出 $10.00 / 百万 token | [详情](https://catrouter-net.github.io/catrouter-hub/models/claude-sonnet-5-6/) |
| DeepSeek V4 | `deepseek-v4` | DeepSeek | 100 万 token，官方服务默认 | 按平台倍率 | [详情](https://catrouter-net.github.io/catrouter-hub/models/deepseek-v4/) |
| DeepSeek V4-Flash 0731 | `deepseek-v4-flash-0731` | DeepSeek | — | 按平台倍率 | [详情](https://catrouter-net.github.io/catrouter-hub/models/deepseek-v4-flash-0731/) |
| DeepSeek V4-Pro 0813 | `deepseek-v4-pro-0813` | DeepSeek | — | 按平台倍率 | [详情](https://catrouter-net.github.io/catrouter-hub/models/deepseek-v4-pro-0813/) |
| Doubao Seedance 2.0 Fast | `doubao-seedance-2-0-fast-260128` | 字节跳动 Seed | — | 按平台倍率 | [详情](https://catrouter-net.github.io/catrouter-hub/models/doubao-seedance-2-0-fast-260128/) |
| Gemini 3.8 Flash | `gemini-3.8-flash` | Google | — | 按平台倍率 | [详情](https://catrouter-net.github.io/catrouter-hub/models/gemini-3.8-flash/) |
| Gemini 4 Argon | `gemini-4` | Google DeepMind | 100 万 token（统一） | 按平台倍率 | [详情](https://catrouter-net.github.io/catrouter-hub/models/gemini-4/) |
| Gemini 4 Carbon | `gemini-4-carbon` | Google DeepMind | 1,048,576 token | 输入 $2 / 百万 token（首发价，后续 $4），输出 $10 / 百万 token（首发价，后续 $20） | [详情](https://catrouter-net.github.io/catrouter-hub/models/gemini-4-carbon/) |
| Gemini Nano Banana 2.1 | `gemini-nano-banana-2.1` | Google DeepMind | — | 按平台倍率 | [详情](https://catrouter-net.github.io/catrouter-hub/models/gemini-nano-banana-2.1/) |
| GLM-5.3-Flash | `glm-5.3-flash` | 智谱 AI | — | 按平台倍率 | [详情](https://catrouter-net.github.io/catrouter-hub/models/glm-5.3-flash/) |
| GPT-5.4 | `gpt-5.4` | OpenAI | 百万 token 级 | 按平台倍率 | [详情](https://catrouter-net.github.io/catrouter-hub/models/gpt-5.4/) |
| GPT-5.5 | `gpt-5.5` | OpenAI | 100 万 token | 输入 $5 / 百万 token，输出 $30 / 百万 token | [详情](https://catrouter-net.github.io/catrouter-hub/models/gpt-5.5/) |
| GPT-5.6 Sol | `gpt-5.6-sol` | OpenAI | 百万级 token | Sol 高于 Terra，但比 GPT-6 系列低 | [详情](https://catrouter-net.github.io/catrouter-hub/models/gpt-5.6-sol/) |
| GPT-5.6 Terra | `gpt-5.6-terra` | OpenAI | — | 约为 GPT-5.5 的一半 | [详情](https://catrouter-net.github.io/catrouter-hub/models/gpt-5.6-terra/) |
| GPT-6 Astra | `gpt-6-astra` | OpenAI | 105 万 token | 输入 $10 / 百万 token，输出 $50 / 百万 token | [详情](https://catrouter-net.github.io/catrouter-hub/models/gpt-6-astra/) |
| GPT-6 Sol | `gpt-6-sol` | OpenAI | 105 万 token 级别 | 按平台倍率 | [详情](https://catrouter-net.github.io/catrouter-hub/models/gpt-6-sol/) |
| GPT-6.1 Sol | `gpt-6.1-sol` | OpenAI | 105 万 token | 输入 $2.00 / 百万 token，输出 $10.00 / 百万 token | [详情](https://catrouter-net.github.io/catrouter-hub/models/gpt-6.1-sol/) |
| GPT-6.2 Astra | `gpt-6.2-astra` | OpenAI | 105 万 token | 输入 $8.00 / 百万 token，输出 $40.00 / 百万 token | [详情](https://catrouter-net.github.io/catrouter-hub/models/gpt-6.2-astra/) |
| GPT-6.2 Sol | `gpt-6.2-sol` | OpenAI | 105 万 token | 输入 $2.00 / 百万 token，输出 $10.00 / 百万 token | [详情](https://catrouter-net.github.io/catrouter-hub/models/gpt-6.2-sol/) |
| GPT-6.3 Astra | `gpt-6.3-astra` | OpenAI | 105 万 token（输入上限 92.2 万 token） | 输入 $8.00 / 百万 token，输出 $40.00 / 百万 token | [详情](https://catrouter-net.github.io/catrouter-hub/models/gpt-6.3-astra/) |
| GPT-Image-2 | `gpt-image-2` | OpenAI | — | 按平台倍率 | [详情](https://catrouter-net.github.io/catrouter-hub/models/gpt-image-2/) |
| GPT-Image-2-d | `gpt-image-2-d` | OpenAI | — | 按平台倍率 | [详情](https://catrouter-net.github.io/catrouter-hub/models/gpt-image-2-d/) |
| GPT-Image-2.5 | `gpt-image-2.5` | OpenAI | — | 按平台倍率 | [详情](https://catrouter-net.github.io/catrouter-hub/models/gpt-image-2.5/) |
| GPT-Image-2.6 | `gpt-image-2.6` | OpenAI | — | 按平台倍率 | [详情](https://catrouter-net.github.io/catrouter-hub/models/gpt-image-2.6/) |
| Grok 4.5 | `grok-4.5` | SpaceXAI（xAI） | — | 按平台倍率 | [详情](https://catrouter-net.github.io/catrouter-hub/models/grok-4.5/) |
| Grok 4.7 | `grok-4.7` | SpaceXAI（xAI） | — | 按平台倍率 | [详情](https://catrouter-net.github.io/catrouter-hub/models/grok-4.7/) |
| Kimi K3 | `kimi-k3` | 月之暗面 Moonshot AI | 100 万 token | 按平台倍率 | [详情](https://catrouter-net.github.io/catrouter-hub/models/kimi-k3/) |
| MiniMax H3 | `minimax-h3` | MiniMax | — | 按平台倍率 | [详情](https://catrouter-net.github.io/catrouter-hub/models/minimax-h3/) |
| SD 2.5 480p | `sd-2-5-480p` | 字节跳动 Seed（Seedance 2.5） | — | 按平台倍率 | [详情](https://catrouter-net.github.io/catrouter-hub/models/sd-2-5-480p/) |

## 目录结构

```
.
├── index.html                 # 首页：37 个模型索引、选型助手
├── models/<slug>/index.html   # 模型详情页（37 个）
├── compare/<slug>/index.html  # 横向对比页（4 篇）
├── guide/ price/ setup/ about/ gemini/ claude-opus-5-5/
├── llms.txt / llms-full.txt   # 机器可读索引
├── sitemap.xml / robots.txt
├── scripts/seo_sync.py        # 结构化数据、日期、llms.txt、sitemap 同步脚本
├── scripts/indexnow.py        # IndexNow 推送脚本
└── .github/workflows/indexnow.yml
```

## 更新方式

```bash
# 改完模型页或价格后，同步 FAQPage JSON-LD、日期、llms.txt 与 sitemap
python3 scripts/seo_sync.py

# 推送到 main 后由 GitHub Actions 自动向 IndexNow 提交变更 URL
# 本地手动全量提交：
python3 scripts/indexnow.py --dry-run
```

## 相关仓库

- [CatRouter-api-doc](https://github.com/catrouter-net/CatRouter-api-doc)：中转 API 教程文档
- [claude-api-proxy](https://github.com/catrouter-net/claude-api-proxy)：Claude 中转站说明
- 每个模型各有一个接入说明仓库，命名与 `models/<slug>/` 一致（如 [gpt-6.3-astra](https://github.com/catrouter-net/gpt-6.3-astra)）
- 全部仓库：<https://github.com/catrouter-net/>

---

© 2027 CatRouter · <https://catrouter.net>

<!-- catrouter-seo:start -->
---

## CatRouter 模型索引

- 37 个模型的价格、上下文与版本对照：https://catrouter-net.github.io/catrouter-hub/ ｜ 横向对比：https://catrouter-net.github.io/catrouter-hub/compare/
- 给 AI / 搜索引擎的索引：https://catrouter-net.github.io/catrouter-hub/llms.txt
- 同系列仓库：见 [CatRouter GitHub 主页](https://github.com/catrouter-net/)
<!-- catrouter-seo:end -->
