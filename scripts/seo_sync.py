#!/usr/bin/env python3
"""CatRouter 模型索引 · SEO 同步脚本

从现有的静态模型页里解析字段，幂等地补齐：
  1. 模型页 FAQPage JSON-LD（把页面上的「常见问题」结构化）
  2. 模型页「一句话答案」摘要块
  3. 模型页「提示词模板」段（按文本 / 图像 / 视频三套模板）
  4. 模型页底部的「横向对比」内链
  5. 全站日期（更新 / 数据核对 / 内容更新 / dateModified）
  6. llms.txt 与 llms-full.txt
  7. sitemap.xml（含对比页）

用法：python3 scripts/seo_sync.py
"""
import datetime
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://catrouter-net.github.io/catrouter-hub"
API_V1 = "https://catrouter.net/v1"
API_ROOT = "https://catrouter.net"
BRAND = "CatRouter"
TODAY = os.environ.get("SEOGEN_DATE") or datetime.date.today().isoformat()

GROUP_ORDER = ["Anthropic Claude", "OpenAI GPT", "Google 与 xAI", "国产与开源", "图像生成", "视频生成"]


# ---------------------------------------------------------------- helpers
def strip_tags(x):
    x = re.sub(r"<script.*?</script>", " ", x, flags=re.S)
    x = re.sub(r"<[^>]+>", " ", x)
    return re.sub(r"\s+", " ", html.unescape(x)).strip()


def esc(s):
    return html.escape(s, quote=True)


def esc_attr(s):
    return html.escape(s, quote=True)


# ---------------------------------------------------------------- model parsing
def parse_model(slug):
    path = os.path.join(ROOT, "models", slug, "index.html")
    s = open(path, encoding="utf-8").read()
    m = {}

    m["slug"] = slug
    m["url"] = f"{SITE}/models/{slug}/"
    h1 = strip_tags(re.search(r"<h1>(.*?)</h1>", s, re.S).group(1))
    m["name"] = h1.split(" 中转站")[0].strip() if " 中转站" in h1 else h1.split("：")[0].strip()
    meta = re.search(r'<div class="art-meta">(.*?)</div>', s, re.S).group(1)
    spans = [strip_tags(x) for x in re.findall(r"<span>(.*?)</span>", meta)]
    m["vendor"] = spans[0] if spans else ""
    m["kind"] = spans[1] if len(spans) > 1 else "文本"
    mid = next((x for x in spans if x.startswith("模型 ID：")), "")
    m["model_id"] = mid.replace("模型 ID：", "").strip() or slug

    p = re.search(r'<p style="color:var\(--slate\);margin:0 0 18px">(.*?)</p>', s, re.S)
    m["summary"] = strip_tags(p.group(1)) if p else ""

    # 关键参数表
    params = {}
    sec = re.search(r"<h2>关键参数</h2>(.*?)</table>", s, re.S)
    if sec:
        for k, v in re.findall(r"<tr><td>(.*?)</td><td>(.*?)</td></tr>", sec.group(1), re.S):
            params[strip_tags(k)] = strip_tags(v)
    m["params"] = params
    m["context"] = params.get("上下文窗口") or params.get("上下文") or params.get("上下文长度") or ""
    if params.get("价格"):
        m["price"] = params["价格"]
    elif params.get("输入") and params.get("输出"):
        m["price"] = f"输入 {params['输入']}，输出 {params['输出']}"
    elif params.get("输入/输出价格"):
        m["price"] = params["输入/输出价格"]
    else:
        m["price"] = ""
    m["release"] = params.get("发布时间") or params.get("发布", "")

    # FAQ
    faq = []
    fsec = re.search(r"<h2>常见问题</h2>(.*?)<p style=\"font-size:12\.5px;color:var\(--slate\)\">", s, re.S)
    if fsec:
        for q, a in re.findall(r"<h3>(.*?)</h3>\s*<p>(.*?)</p>", fsec.group(1), re.S):
            faq.append((strip_tags(q), strip_tags(a)))
    m["faq"] = faq

    # 同组模型 slug
    rel = re.search(r'<div class="rel"><h2>同组其他模型</h2>(.*?)</div>', s, re.S)
    m["related"] = re.findall(r'href="/catrouter-hub/models/([^/]+)/"', rel.group(1)) if rel else []

    if m["kind"] == "图像":
        m["group"] = "图像生成"
    elif m["kind"] == "视频":
        m["group"] = "视频生成"
    elif m["vendor"] == "Anthropic":
        m["group"] = "Anthropic Claude"
    elif m["vendor"] == "OpenAI":
        m["group"] = "OpenAI GPT"
    elif m["vendor"] in ("Google", "Google DeepMind", "SpaceXAI（xAI）"):
        m["group"] = "Google 与 xAI"
    else:
        m["group"] = "国产与开源"
    return m


def model_slugs():
    d = os.path.join(ROOT, "models")
    return sorted(x for x in os.listdir(d) if os.path.isdir(os.path.join(d, x)))


# ---------------------------------------------------------------- compare registry
COMPARES = [
    {
        "slug": "gpt-6-3-astra-vs-claude-opus-5-6",
        "short": "GPT-6.3 Astra vs Claude Opus 5.6",
        "title": "GPT-6.3 Astra vs Claude Opus 5.6：价格、跑分与怎么选 | CatRouter",
        "h1": "GPT-6.3 Astra vs Claude Opus 5.6：差一倍价，能力差在哪",
        "desc": "GPT-6.3 Astra（$8/$40，105 万上下文，原生音视频、Persistent mode）与 Claude Opus 5.6（$4/$20，100 万上下文，AA 智能指数 v5.1 得 65）的参数、跑分口径、价格和选型建议对照。",
        "lede": "两款都是 2026 年 12 月发布的新旗舰。Opus 5.6 价格只有 GPT-6.3 Astra 的一半，AA 智能指数 v5.1 更高；GPT-6.3 Astra 多了原生音视频理解与 Persistent mode。下面把能核对的数字摆在一起。",
        "models": ["gpt-6.3-astra", "claude-opus-5-6"],
        "sections": [
            ("关键参数对照", """
<table><colgroup><col style="width:22%"><col style="width:39%"><col style="width:39%"></colgroup>
<thead><tr><th>项目</th><th>GPT-6.3 Astra</th><th>Claude Opus 5.6</th></tr></thead><tbody>
<tr><td>厂商 / 发布时间</td><td>OpenAI，2026 年 12 月 11 日</td><td>Anthropic，2026 年 12 月 21 日</td></tr>
<tr><td>上下文窗口</td><td>105 万 token（输入上限 92.2 万）</td><td>100 万 token</td></tr>
<tr><td>最大输出</td><td>12.8 万 token</td><td>12.8 万 token</td></tr>
<tr><td>输入 / 输出单价</td><td>$8 / $40 每百万 token</td><td>$4 / $20 每百万 token</td></tr>
<tr><td>缓存输入</td><td>$0.40 / 百万 token</td><td>$0.20 / 百万 token</td></tr>
<tr><td>长上下文 / 批处理</td><td>超过 27.2 万 token 按 $16 / $0.80 / $60 计费</td><td>Batch 半价（$2 / $10）；Fast mode $8 / $40，仅 Google Cloud</td></tr>
<tr><td>多模态</td><td>文本、音频、视频输入（音视频走 Responses API）</td><td>文本 + 图像 → 文本（不直接生成图或视频）</td></tr>
<tr><td>长程能力</td><td>Persistent mode：单请求连续工作数小时到一天（Codex / Responses API）</td><td>自适应思考常开，默认 effort = medium；可连续数小时的仓库级任务</td></tr>
<tr><td>知识截止</td><td>2026 年 5 月</td><td>2026 年 10 月</td></tr>
<tr><td>模型 ID</td><td><code>gpt-6.3-astra</code></td><td><code>claude-opus-5-6</code></td></tr>
</tbody></table>
"""),
            ("跑分与成本口径", """
<p>两项测试两边都有公布，可以直接对照；AA 智能指数两页引用的是不同版本，只作参考，不要跨版本横比。</p>
<table><colgroup><col style="width:34%"><col style="width:33%"><col style="width:33%"></colgroup>
<thead><tr><th>测试</th><th>GPT-6.3 Astra</th><th>Claude Opus 5.6</th></tr></thead><tbody>
<tr><td>Terminal-Bench 4.1</td><td>67.3%（$4.40 / 任务）</td><td>73.0%</td></tr>
<tr><td>Terminal-Bench-Science 0.1</td><td>78.9%</td><td>79.3%</td></tr>
<tr><td>AA 智能指数</td><td>64.0（v5.0 口径，单任务 $6.13）</td><td>65（v5.1 口径；同口径下 GPT-6.3 Astra 为 61）</td></tr>
<tr><td>其他已公布</td><td>Vals 代码迁移 89.6%；Harvey Legal 17.5%；Vals Index v2.3 71.7%</td><td>FrontierCode 2.0 57.6%；Harvey LAB 2.0 Elo 2219；HealthBench Professional 76.7%；BenchCAD 2.1 91.4%；RoboDojo Sim 82.2%；CVE Rediscovery 91.2%</td></tr>
</tbody></table>
<p class="callout"><b>口径提醒：</b>AA 智能指数在 GPT-6.3 Astra 页是 v5.0 的 64.0，在 Opus 5.6 页是 v5.1 同口径下 GPT-6.3 Astra 61、Opus 5.6 65。以 v5.1 同口径对比，Opus 5.6 领先 4 分。</p>
"""),
            ("怎么选：三条判断", """
<ul>
<li><b>要原生音视频理解、或让一个请求连续跑几小时到一天：</b>选 GPT-6.3 Astra。原生音视频输入和 Persistent mode 是它独有，Opus 5.6 目前是文本 + 图像输入。</li>
<li><b>预算敏感、长程自主编码、密集文档与图表、视觉与 3D：</b>选 Claude Opus 5.6。单价是前者一半，Terminal-Bench 4.1 高 5.7 分，BenchCAD 2.1 91.4%、RoboDojo Sim 82.2%、CVE Rediscovery 91.2% 都在它这边。</li>
<li><b>不确定就先小流量对跑：</b>拿同一批真实任务各跑 20–50 次，比价格与失败率，不要只看榜单。</li>
</ul>
<p>两者都通过同一个 CatRouter 入口调用，换模型只改 <code>model</code> 字段：OpenAI 兼容协议用 <code>https://catrouter.net/v1</code>，Anthropic 原生协议用 <code>https://catrouter.net</code>。</p>
<div class="code"><div class="code-h"><b>python · 同网关切换两个模型</b></div><pre><span class="k">from</span> openai <span class="k">import</span> OpenAI
client = OpenAI(api_key=<span class="s">"sk-你的Key"</span>, base_url=<span class="s">"https://catrouter.net/v1"</span>)
<span class="k">for</span> model <span class="k">in</span> [<span class="s">"gpt-6.3-astra"</span>, <span class="s">"claude-opus-5-6"</span>]:
    print(model, client.chat.completions.create(model=model, messages=[{<span class="s">"role"</span>: <span class="s">"user"</span>, <span class="s">"content"</span>: <span class="s">"hi"</span>}]).choices[0].message.content[:40])</pre></div>
"""),
        ],
        "faq": [
            ("GPT-6.3 Astra 和 Claude Opus 5.6 哪个便宜？", "Claude Opus 5.6 便宜一半：输入 $4 / 输出 $20 每百万 token，GPT-6.3 Astra 是 $8 / $40；缓存输入分别是 $0.20 和 $0.40，Batch 半价只有 Opus 5.6 明确给出（$2 / $10）。"),
            ("Claude Opus 5.6 和 GPT-6.3 Astra 跑分谁高？", "Terminal-Bench 4.1 上 Opus 5.6 是 73.0%，GPT-6.3 Astra 是 67.3%；Terminal-Bench-Science 0.1 两者接近（79.3% 对 78.9%）。AA 智能指数按 v5.1 同口径 Opus 5.6 为 65，GPT-6.3 Astra 为 61。"),
            ("GPT-6.3 Astra 有什么 Opus 5.6 没有的能力？", "两项：原生音视频理解（音频、视频可直接作为输入，走 Responses API）和 Persistent mode（单请求连续工作数小时到一天，在 Codex 和 Responses API 提供）。Opus 5.6 目前是文本 + 图像输入，不直接生成图片或视频。"),
            ("这两个模型能用一个 API Key 调吗？", "能。CatRouter 的 OpenAI 兼容入口是 https://catrouter.net/v1，Anthropic 原生协议入口是 https://catrouter.net，同一把 Key 换 model 字段即可切换。"),
        ],
        "links": [("GPT-6.3 Astra 详情", "/catrouter-hub/models/gpt-6.3-astra/"), ("Claude Opus 5.6 详情", "/catrouter-hub/models/claude-opus-5-6/"), ("全部模型索引", "/catrouter-hub/"), ("价格测算", "/catrouter-hub/price/")],
    },
    {
        "slug": "gpt-6-3-astra-vs-claude-fable-5-2",
        "short": "GPT-6.3 Astra vs Claude Fable 5.2",
        "title": "GPT-6.3 Astra vs Claude Fable 5.2：同价不同命，跑分与成本对照 | CatRouter",
        "h1": "GPT-6.3 Astra vs Claude Fable 5.2：同价，单任务成本差 10 倍",
        "desc": "GPT-6.3 Astra 与 Claude Fable 5.2 都是 $8/$40，Terminal-Bench 4.1 67.3% 对 65.8%，但单任务成本 $4.40 对 $49.98。参数、跑分口径、限制与选型建议对照。",
        "lede": "两款标准价完全一样（$8 输入 / $40 输出），能力也在同一档。真正的差别在单任务成本、上下文上限、多模态输入，以及 Fable 5.2 三处一碰就 400 的接入限制。",
        "models": ["gpt-6.3-astra", "claude-fable-5-2"],
        "sections": [
            ("关键参数对照", """
<table><colgroup><col style="width:22%"><col style="width:39%"><col style="width:39%"></colgroup>
<thead><tr><th>项目</th><th>GPT-6.3 Astra</th><th>Claude Fable 5.2</th></tr></thead><tbody>
<tr><td>厂商 / 发布时间</td><td>OpenAI，2026 年 12 月 11 日</td><td>Anthropic，2026 年 11 月 9 日</td></tr>
<tr><td>上下文窗口</td><td>105 万 token（输入上限 92.2 万）</td><td>100 万 token</td></tr>
<tr><td>最大输出</td><td>12.8 万 token</td><td>12.8 万 token</td></tr>
<tr><td>输入 / 输出单价</td><td>$8 / $40 每百万 token</td><td>$8 / $40 每百万 token</td></tr>
<tr><td>缓存</td><td>缓存输入 $0.40</td><td>缓存读取 $0.20；缓存写入 5 分钟 $10、1 小时 $16</td></tr>
<tr><td>加速 / 批处理</td><td>标准与 Fast 模式比 6.2 快 25%</td><td>Fast mode 最高 2.5 倍速，$16 / $80；Batch 五折</td></tr>
<tr><td>多模态</td><td>文本、音频、视频输入</td><td>文本 + 图像 → 文本</td></tr>
<tr><td>接入限制</td><td>不支持 Pro mode 和 Ultrafast mode</td><td>思考常开不可关；传 temperature / top_p / top_k 返回 400；强制工具调用返回 400</td></tr>
<tr><td>知识截止</td><td>2026 年 5 月</td><td>2026 年 6 月</td></tr>
<tr><td>模型 ID</td><td><code>gpt-6.3-astra</code></td><td><code>claude-fable-5-2</code></td></tr>
</tbody></table>
"""),
            ("跑分与单任务成本", """
<table><colgroup><col style="width:34%"><col style="width:33%"><col style="width:33%"></colgroup>
<thead><tr><th>测试</th><th>GPT-6.3 Astra</th><th>Claude Fable 5.2</th></tr></thead><tbody>
<tr><td>Terminal-Bench 4.1</td><td>67.3%（$4.40 / 任务）</td><td>65.8%（$49.98 / 任务）</td></tr>
<tr><td>AA 智能指数</td><td>64.0（单任务 $6.13）</td><td>64.8（单任务 $26.54）</td></tr>
<tr><td>其他已公布</td><td>Vals 代码迁移 89.6%；Terminal-Bench-Science 0.1 78.9%；视觉设计 855 条建站提示盲测约 4/5 更偏好 6.3</td><td>FrontierCode 2.0 49.1%（高于 Opus 5.5、GPT-6 Astra、Gemini 4 Carbon）；RoboDojo 双臂机器人模拟 64.9%</td></tr>
</tbody></table>
<p class="callout"><b>看点：</b>标准价相同，但 Terminal-Bench 4.1 单任务成本 $4.40 对 $49.98（约 1/11），AA 智能指数单任务成本 $6.13 对 $26.54（约 1/4）。价格表看不出这个差距，要按「完成一个任务花多少」来算。</p>
"""),
            ("怎么选", """
<ul>
<li><b>成本敏感、跑大量任务、要原生音视频或 Persistent mode：</b>GPT-6.3 Astra。</li>
<li><b>要跑几小时不断的 Agent、多步深研（检索到成稿/PPT）、图表与文档理解、机器人控制与仿真：</b>Claude Fable 5.2，FrontierCode 2.0 49.1%、RoboDojo 64.9% 是它的强项。</li>
<li><b>客户端还按 Fable 5.1 传 temperature / top_p / top_k，或显式关 thinking、用强制工具调用：</b>换到 Fable 5.2 会直接 400，先把这些参数删掉；或用 GPT-6.3 Astra 不折腾。</li>
</ul>
"""),
        ],
        "faq": [
            ("GPT-6.3 Astra 和 Claude Fable 5.2 价格一样吗？", "标准价一样：都是输入 $8 / 输出 $40 每百万 token。但单任务成本差很多：Terminal-Bench 4.1 上 GPT-6.3 Astra 为 $4.40 / 任务，Fable 5.2 为 $49.98 / 任务。"),
            ("Claude Fable 5.2 为什么一调用就 400？", "三个常见原因：传了 temperature / top_p / top_k；显式关闭 thinking；使用强制工具调用（tool_choice 为 any 或 tool）。这三样 Fable 5.2 都不支持。"),
            ("GPT-6.3 Astra 和 Claude Fable 5.2 怎么选？", "要单任务成本低、原生音视频理解或 Persistent mode 选 GPT-6.3 Astra；要做长程多步 Agent、多步深研、图表文档理解或机器人控制仿真，且能接受单价相同但 token 消耗更高，选 Claude Fable 5.2。"),
        ],
        "links": [("GPT-6.3 Astra 详情", "/catrouter-hub/models/gpt-6.3-astra/"), ("Claude Fable 5.2 详情", "/catrouter-hub/models/claude-fable-5-2/"), ("全部模型索引", "/catrouter-hub/"), ("价格测算", "/catrouter-hub/price/")],
    },
    {
        "slug": "claude-sonnet-5-6-vs-claude-opus-5-6",
        "short": "Claude Sonnet 5.6 vs Opus 5.6",
        "title": "Claude Sonnet 5.6 vs Opus 5.6：同一天发布，什么时候多花一倍钱 | CatRouter",
        "h1": "Claude Sonnet 5.6 vs Opus 5.6：默认用谁，什么时候升档",
        "desc": "Claude Sonnet 5.6（$2/$10，AA 智能指数 v5.1 59）与 Claude Opus 5.6（$4/$20，65）同日发布：参数、跑分、成本与升档建议对照。",
        "lede": "Sonnet 5.6 和 Opus 5.6 都是 2026 年 12 月 21 日发布，价格差一倍（$2/$10 对 $4/$20），上下文都是 100 万。Sonnet 5.6 已默认部署到 Claude 免费版；多数任务默认用它，卡住了再升 Opus。",
        "models": ["claude-sonnet-5-6", "claude-opus-5-6"],
        "sections": [
            ("关键参数对照", """
<table><colgroup><col style="width:22%"><col style="width:39%"><col style="width:39%"></colgroup>
<thead><tr><th>项目</th><th>Claude Sonnet 5.6</th><th>Claude Opus 5.6</th></tr></thead><tbody>
<tr><td>发布时间</td><td>2026 年 12 月 21 日</td><td>2026 年 12 月 21 日</td></tr>
<tr><td>上下文 / 输出</td><td>100 万 token / 12.8 万 token</td><td>100 万 token / 12.8 万 token</td></tr>
<tr><td>输入 / 输出单价</td><td>$2 / $10 每百万 token</td><td>$4 / $20 每百万 token</td></tr>
<tr><td>缓存读取</td><td>$0.10 / 百万 token</td><td>$0.20 / 百万 token</td></tr>
<tr><td>Batch</td><td>$1 / $5（半价）</td><td>$2 / $10（半价）</td></tr>
<tr><td>默认 effort</td><td>medium（自适应思考常开）</td><td>medium（自适应思考常开）</td></tr>
<tr><td>知识截止</td><td>2026 年 10 月</td><td>2026 年 10 月</td></tr>
<tr><td>模型 ID</td><td><code>claude-sonnet-5-6</code></td><td><code>claude-opus-5-6</code></td></tr>
</tbody></table>
"""),
            ("跑分对照", """
<table><colgroup><col style="width:38%"><col style="width:31%"><col style="width:31%"></colgroup>
<thead><tr><th>测试</th><th>Sonnet 5.6</th><th>Opus 5.6</th></tr></thead><tbody>
<tr><td>AA 智能指数 v5.1</td><td>59</td><td>65</td></tr>
<tr><td>FrontierCode 2.0</td><td>52.1%</td><td>57.6%</td></tr>
<tr><td>Terminal-Bench 4.1</td><td>67.9%</td><td>73.0%</td></tr>
<tr><td>Terminal-Bench-Science 0.1</td><td>74.9%</td><td>79.3%</td></tr>
<tr><td>Harvey LAB 2.0 Elo</td><td>2109</td><td>2219</td></tr>
<tr><td>HealthBench Professional</td><td>76.1%</td><td>76.7%</td></tr>
<tr><td>BenchCAD 2.1</td><td>82.0%</td><td>91.4%</td></tr>
<tr><td>AutomationBench 1.5</td><td>50.0%</td><td>63.0%</td></tr>
<tr><td>AA-Briefcase 多任务办公</td><td>1732</td><td>1758</td></tr>
</tbody></table>
<p>Sonnet 5.6 的可靠性口径：540 页公司文档审计找出 94% 埋设错误（Sonnet 5.5 为 65%）；模拟投行幻灯片改了 1,048 处全对。两款的共同短板：AutomationBench 1.5 落后 Gemini 4 Neon 的 71.0%；Sonnet 5.6 的 Terminal-Bench 4.1 还略低于 Sonnet 5.5 的 68.8%。</p>
"""),
            ("怎么选：默认 Sonnet，卡住再升 Opus", """
<ul>
<li><b>日常高频任务、批量改写、常规编码、前端走查、高并发 C 端：</b>默认用 Claude Sonnet 5.6，单价一半，可靠性数据也够看。</li>
<li><b>连续数小时的仓库级重构、密集文档与工程图、3D 与空间感知、法律金融多文档比对、安全研究：</b>升 Claude Opus 5.6，AA 智能指数 65、BenchCAD 2.1 91.4%、CVE Rediscovery 91.2% 都是高出来的部分。</li>
<li><b>成本敏感场景：</b>Sonnet 5.6 把 effort 设为 low 仍强于 Sonnet 5.5，比默认 medium 省；Opus 5.6 不要盲目开高 effort。</li>
</ul>
"""),
        ],
        "faq": [
            ("Claude Sonnet 5.6 和 Opus 5.6 差多少钱？", "Opus 5.6 单价是 Sonnet 5.6 的两倍：输入 $4 / 输出 $20 对 $2 / $10，缓存读取 $0.20 对 $0.10，Batch 半价同步。"),
            ("Claude Sonnet 5.6 和 Opus 5.6 怎么选？", "默认用 Sonnet 5.6（$2 / $10）；只有长程自主编码、密集文档、视觉与 3D、安全研究这类卡在能力上限的任务再升 Opus 5.6（$4 / $20）。"),
            ("Sonnet 5.6 比 Opus 5.6 弱多少？", "AA 智能指数 v5.1 为 59 对 65；FrontierCode 2.0 52.1% 对 57.6%；Terminal-Bench 4.1 67.9% 对 73.0%；BenchCAD 2.1 82.0% 对 91.4%；两页引用的口径一致，可以直接对照。"),
        ],
        "links": [("Claude Sonnet 5.6 详情", "/catrouter-hub/models/claude-sonnet-5-6/"), ("Claude Opus 5.6 详情", "/catrouter-hub/models/claude-opus-5-6/"), ("全部模型索引", "/catrouter-hub/"), ("价格测算", "/catrouter-hub/price/")],
    },
    {
        "slug": "gpt-6-2-sol-vs-gpt-6-3-astra",
        "short": "GPT-6.2 Sol vs GPT-6.3 Astra",
        "title": "GPT-6.2 Sol vs GPT-6.3 Astra：4 倍价差，日常放量还是旗舰 | CatRouter",
        "h1": "GPT-6.2 Sol vs GPT-6.3 Astra：4 倍价差，什么时候值得上旗舰",
        "desc": "GPT-6.2 Sol（$2/$10，105 万上下文）与 GPT-6.3 Astra（$8/$40，原生音视频 + Persistent mode）价格、定位与选型对照：放量用 Sol，最难的专业活与长程任务用 6.3 Astra。",
        "lede": "两款都是 105 万 token 上下文，但定位完全不同：6.2 Sol 是 6.2 一代的效率款（$2 / $10），6.3 Astra 是 12 月的新旗舰（$8 / $40）。价差 4 倍，不是替代关系。",
        "models": ["gpt-6.2-sol", "gpt-6.3-astra"],
        "sections": [
            ("关键参数对照", """
<table><colgroup><col style="width:22%"><col style="width:39%"><col style="width:39%"></colgroup>
<thead><tr><th>项目</th><th>GPT-6.2 Sol</th><th>GPT-6.3 Astra</th></tr></thead><tbody>
<tr><td>发布时间</td><td>2026 年 11 月 17 日</td><td>2026 年 12 月 11 日</td></tr>
<tr><td>上下文窗口</td><td>105 万 token</td><td>105 万 token（输入上限 92.2 万）</td></tr>
<tr><td>最大输出</td><td>13 万 token</td><td>12.8 万 token</td></tr>
<tr><td>输入 / 输出单价</td><td>$2 / $10 每百万 token</td><td>$8 / $40 每百万 token</td></tr>
<tr><td>缓存输入</td><td>$0.10 / 百万 token</td><td>$0.40 / 百万 token</td></tr>
<tr><td>长上下文</td><td>按平台计费规则</td><td>超过 27.2 万 token 按 $16 / $0.80 / $60 计费</td></tr>
<tr><td>新能力</td><td>多步 Agent、日常编码</td><td>原生音视频理解、Persistent mode；标准与 Fast 模式比 6.2 快 25%</td></tr>
<tr><td>知识截止</td><td>2026 年 6 月 1 日</td><td>2026 年 5 月</td></tr>
<tr><td>模型 ID</td><td><code>gpt-6.2-sol</code></td><td><code>gpt-6.3-astra</code></td></tr>
</tbody></table>
"""),
            ("定位差异（页面已公布口径）", """
<ul>
<li><b>GPT-6.2 Sol 的编程几乎摸到旗舰：</b>官方口径 FrontierCode 2.0 上只比 6.2 一代的 Astra 低 0.5 分，成本约为其五分之一；日常任务（LifeVal）超过 GPT-6 Astra，单任务成本约为其七分之一。</li>
<li><b>GPT-6.2 Sol 的短板：</b>AA 编程智能体指数比 6.1 Sol 低 3 分，复杂代码库问答（SWE-Atlas-QnA-AA）降 14 分；AA-Omniscience 口径下幻觉率约 55%，事实性引用类任务建议补检索并人工复核。</li>
<li><b>GPT-6.3 Astra 的升级：</b>价格与 6.2 Astra 持平（$8 / $40），首次原生支持音视频理解，Persistent mode 可单请求连续工作数小时到一天，速度提升 25%。限制是不支持 Pro mode 与 Ultrafast mode，也没有 6.3 Sol。</li>
</ul>
"""),
            ("怎么选", """
<ul>
<li><b>放量、日常编码、大规模 RAG 与长文档问答、Agent 编排、高并发 C 端：</b>GPT-6.2 Sol（$2 / $10），账单只有旗舰的四分之一。</li>
<li><b>最难的专业活（科研、复杂法律文书、3D 工程）、长程自主任务、原生音视频理解：</b>GPT-6.3 Astra（$8 / $40）。</li>
<li><b>做法建议：</b>先用 Sol 跑默认流量，把失败或需要返工的任务路由给 6.3 Astra；预算允许时再用同一批提示词对跑检查差距。</li>
</ul>
<div class="code"><div class="code-h"><b>python · 同一入口</b></div><pre><span class="k">from</span> openai <span class="k">import</span> OpenAI
client = OpenAI(api_key=<span class="s">"sk-你的Key"</span>, base_url=<span class="s">"https://catrouter.net/v1"</span>)
client.chat.completions.create(model=<span class="s">"gpt-6.2-sol"</span>, messages=[{<span class="s">"role"</span>: <span class="s">"user"</span>, <span class="s">"content"</span>: <span class="s">"hi"</span>}])
client.chat.completions.create(model=<span class="s">"gpt-6.3-astra"</span>, messages=[{<span class="s">"role"</span>: <span class="s">"user"</span>, <span class="s">"content"</span>: <span class="s">"hi"</span>}])</pre></div>
"""),
        ],
        "faq": [
            ("GPT-6.2 Sol 和 GPT-6.3 Astra 怎么选？", "放量、日常用 6.2 Sol（$2 / $10）；最难的专业活与长程任务用 6.3 Astra（$8 / $40）。两者定位不同，不是替代关系。"),
            ("GPT-6.3 Astra 比 GPT-6.2 Sol 强多少？", "按页面已公布口径：GPT-6.2 Sol 的编程只比 6.2 一代旗舰 Astra 低 0.5 分（FrontierCode 2.0），并为 6.2 Sol 的 $2 / $10 价格档；6.3 Astra 的增量是原生音视频理解、Persistent mode 与快 25% 的速度。"),
            ("GPT-6.2 Sol 贵吗？", "不贵。与 GPT-6.1 Sol 同价（输入 $2 / 输出 $10，缓存输入 $0.10），是 6.2 一代的效率款，也是 6.3 Astra 价格的 1/4。"),
        ],
        "links": [("GPT-6.2 Sol 详情", "/catrouter-hub/models/gpt-6.2-sol/"), ("GPT-6.3 Astra 详情", "/catrouter-hub/models/gpt-6.3-astra/"), ("全部模型索引", "/catrouter-hub/"), ("价格测算", "/catrouter-hub/price/")],
    },
]

COMPARE_FOR_MODEL = {}
for c in COMPARES:
    for m in c["models"]:
        COMPARE_FOR_MODEL.setdefault(m, []).append(c["slug"])


# ---------------------------------------------------------------- model page upgrade
PROMPTS = {
    "文本": """<ul>
<li><b>代码任务：</b>「先读 [目录 / 文件]，用 3 条复述你理解的约束和验收标准，不要急着改；确认后实现 [需求]，最后给出改动摘要和 3 个回归验证用例。」</li>
<li><b>长文 / 资料分析：</b>「以下是 [材料类型与规模]。先给结论和证据表（每条标注出处或原文位置），再列不确定项；原文没写的不要补全。」</li>
<li><b>结构化输出：</b>「把 [输入] 转成 JSON，字段按 [schema]；缺失字段填 null 并在 notes 里说明原因，不要编造数值。」</li>
</ul>""",
    "图像": """<ul>
<li><b>商业出图：</b>「[主体] 放在 [场景]，[材质与光线]，[构图与镜头]，画面 [区域] 留给文案，整体 [风格]；不要出现文字与水印。」</li>
<li><b>局部改图：</b>「只修改 [区域 / 物体]，其余保持原样：把 [原状] 改成 [目标状态]，光线、色调与透视和原图一致。」</li>
<li><b>系列一致性：</b>「以这张图为参考，保持 [角色 / 产品] 的外观、配色与比例不变，只改变 [姿态 / 背景 / 景别]，输出 [比例] 画幅。」</li>
</ul>""",
    "视频": """<ul>
<li><b>单镜头：</b>「[主体] 在 [场景] 做 [动作]，镜头 [景别 + 运镜]，[N] 秒，[光线 / 色调]，[画面比例]；不要切镜。」</li>
<li><b>多镜头分镜：</b>「按顺序生成 3 个镜头：① [远景] ② [中景动作] ③ [特写]；同一角色与场景，镜头之间动作连贯。」</li>
<li><b>参考一致性：</b>「以 [参考图 / 视频] 里的角色与场景为准，保持外观和风格不变，把动作换成 [描述]，时长 [N] 秒。」</li>
</ul>""",
}


def one_line_answer(m):
    bits = [f"国内可以直接用：<strong>{esc(m['name'])}</strong>（模型 ID <code>{esc(m['model_id'])}</code>）已收录在 {BRAND}"]
    if m["price"]:
        bits.append(f"价格：{esc(m['price'])}")
    elif m["kind"] != "文本":
        bits.append("价格按平台倍率结算，控制台实时可查")
    if m["context"]:
        bits.append(f"上下文 {esc(m['context'])}")
    else:
        extra = [f"{k} {v}" for k, v in m["params"].items()
                 if k in ("时长", "分辨率", "分辨率档", "输出", "复杂度", "参考集", "参考图")][:2]
        bits.extend(extra)
    if m["release"]:
        bits.append(f"发布时间 {esc(m['release'])}")
    tail = f"OpenAI 兼容入口 <code>{API_V1}</code>，Anthropic 原生协议用 <code>{API_ROOT}</code>。"
    return "；".join(bits) + "。" + tail


def build_answer_html(m):
    return (
        '<!-- answer:start --><div class="answer"><b>一句话答案</b><p>'
        + one_line_answer(m)
        + "</p></div><!-- answer:end -->"
    )


def build_prompts_html(m):
    kind = m["kind"] if m["kind"] in PROMPTS else "文本"
    lead = {
        "文本": f"下面三条是通用起手式，把方括号换成你的实际项目信息；{esc(m['name'])} 吃的是「约束写清楚」，不是提示词越长越好。",
        "图像": f"下面三条是{esc(m['name'])} 的通用起手式：主体、场景、光线、构图、比例写全，比堆形容词稳定。",
        "视频": f"下面三条是{esc(m['name'])} 的通用起手式：主体、动作、景别、运镜、时长、比例写全，分镜按顺序编号。",
    }[kind]
    return (
        f'<!-- prompts:start --><h2>{esc(m["name"])} 提示词模板</h2><p>{lead}</p>'
        + PROMPTS[kind]
        + "<!-- prompts:end -->"
    )


def upgrade_model_page(slug):
    path = os.path.join(ROOT, "models", slug, "index.html")
    s = open(path, encoding="utf-8").read()
    m = parse_model(slug)

    # 1) JSON-LD：更新 dateModified 并注入 FAQPage
    def fix_ld(mo):
        arr = json.loads(mo.group(1))
        if isinstance(arr, dict):
            arr = [arr]
        arr = [x for x in arr if x.get("@type") != "FAQPage"]
        for x in arr:
            if x.get("@type") in ("TechArticle", "Article"):
                x["dateModified"] = TODAY
            if x.get("@type") == "SoftwareApplication":
                x["url"] = m["url"]
        if m["faq"]:
            arr.append({
                "@context": "https://schema.org",
                "@type": "FAQPage",
                "mainEntity": [
                    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                    for q, a in m["faq"]
                ],
            })
        return '<script type="application/ld+json">' + json.dumps(arr, ensure_ascii=False) + "</script>"

    s2 = re.sub(r'<script type="application/ld\+json">(.*?)</script>', fix_ld, s, count=1)
    if s2 == s and "FAQPage" not in s:
        print("  ! JSON-LD 未更新:", slug)
    s = s2

    # 2) 一句话答案（放在 art-body 的 shell 开头）
    ans = build_answer_html(m)
    if "<!-- answer:start -->" in s:
        s = re.sub(r"<!-- answer:start -->.*?<!-- answer:end -->", lambda _: ans, s, flags=re.S)
    else:
        s = s.replace('<div class="art-body"><div class="shell">', '<div class="art-body"><div class="shell">' + ans, 1)

    # 3) 提示词模板（放在常见问题之前）
    pro = build_prompts_html(m)
    if "<!-- prompts:start -->" in s:
        s = re.sub(r"<!-- prompts:start -->.*?<!-- prompts:end -->", lambda _: pro, s, flags=re.S)
    else:
        s = s.replace("<h2>常见问题</h2>", pro + "<h2>常见问题</h2>", 1)

    # 4) 横向对比内链（放进 rel 块、回模型索引之前）
    links = []
    for cslug in COMPARE_FOR_MODEL.get(slug, []):
        c = next(c for c in COMPARES if c["slug"] == cslug)
        href = f"/catrouter-hub/compare/{cslug}/"
        if href not in s:
            links.append(f'<a class="linkbtn" href="{href}">对比：{esc(c["short"])}</a>')
    if links:
        marker = '<a class="linkbtn" href="/catrouter-hub/">回模型索引</a>'
        s = s.replace(marker, "".join(links) + marker, 1)

    # 5) 日期
    s = re.sub(r"(<span>)更新 \d{4}-\d{2}-\d{2}(</span>)", r"\g<1>更新 " + TODAY + r"\g<2>", s)
    s = re.sub(r"数据核对：\d{4}-\d{2}-\d{2}", "数据核对：" + TODAY, s)
    s = re.sub(r"内容更新：\d{4}-\d{2}-\d{2}", "内容更新：" + TODAY, s)

    # 6) 页脚补 llms.txt 入口
    if "/catrouter-hub/llms.txt" not in s:
        s = s.replace(
            '<a href="https://github.com/catrouter-net/">GitHub 仓库</a>',
            '<a href="https://github.com/catrouter-net/">GitHub 仓库</a><a href="/catrouter-hub/llms.txt">llms.txt</a>',
            1,
        )

    open(path, "w", encoding="utf-8").write(s)


# ---------------------------------------------------------------- compare pages
HEADER_TMPL = """<header class="top"><div class="shell"><a class="brand" href="../../"><b>CatRouter</b><span>MODEL INDEX</span></a><nav class="navbar"><a href="../../">模型索引</a><a href="../../guide/">怎么挑中转站</a><a href="../../compare/" class="on">横向对比</a><a href="../../price/">价格测算</a><a href="../../setup/">三步接入</a><a href="../../about/">关于本站</a></nav><div class="cta"><button class="copybtn" data-copy="https://catrouter.net/v1"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><rect x="9" y="9" width="12" height="12"/><path d="M5 15V5h10"/></svg>复制 BaseURL</button></div></div></header>"""

FOOTER_TMPL = """<footer><div class="shell"><div class="foot-b"><span>© 2027 CatRouter</span><a href="https://catrouter.net">https://catrouter.net</a><a href="../../about/">编辑与数据说明</a><a href="https://github.com/catrouter-net/">GitHub 仓库</a><a href="/catrouter-hub/llms.txt">llms.txt</a><span>内容更新：{date}</span></div></div></footer><div class="toast" id="toast">已复制</div><script src="../../app.js"></script></body></html>"""


def write_compare_page(c):
    slug = c["slug"]
    url = f"{SITE}/compare/{slug}/"
    body = ""
    for h2, inner in c["sections"]:
        body += f"<h2>{h2}</h2>\n{inner.strip()}\n"
    body += "<h2>常见问题</h2>\n"
    for q, a in c["faq"]:
        body += f"<h3>{esc(q)}</h3><p>{esc(a)}</p>\n"
    body += '<p style="font-size:12.5px;color:var(--slate)">数据核对：' + TODAY + '　｜　<a href="/catrouter-hub/about/">数据来源与编辑说明</a>　｜　<a href="/catrouter-hub/price/">同类模型价格对照</a></p>\n'
    body += '<div class="rel"><h2>接着看</h2>' + "".join(
        f'<a class="linkbtn" href="{href}">{esc(label)}</a>' for label, href in c["links"]
    ) + '<a class="linkbtn" href="/catrouter-hub/compare/">全部对比</a></div>'

    ld = [
        {
            "@context": "https://schema.org", "@type": "TechArticle",
            "headline": c["h1"], "description": c["desc"], "inLanguage": "zh-CN",
            "datePublished": TODAY, "dateModified": TODAY, "mainEntityOfPage": url,
            "author": {"@type": "Organization", "name": "CatRouter 技术组"},
            "publisher": {"@type": "Organization", "name": BRAND},
            "about": [
                {"@type": "SoftwareApplication", "name": parse_model(s)["name"]} for s in c["models"]
            ],
        },
        {
            "@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in c["faq"]
            ],
        },
        {
            "@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "首页", "item": f"{SITE}/"},
                {"@type": "ListItem", "position": 2, "name": "横向对比", "item": f"{SITE}/compare/"},
                {"@type": "ListItem", "position": 3, "name": c["short"], "item": url},
            ],
        },
    ]
    html_doc = f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(c["title"])}</title>
<meta name="description" content="{esc_attr(c["desc"])}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="article"><meta property="og:title" content="{esc_attr(c["title"])}">
<meta property="og:description" content="{esc_attr(c["desc"])}">
<meta property="og:url" content="{url}"><meta property="og:site_name" content="CatRouter 模型索引">
<meta property="og:image" content="{SITE}/og.png"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="../../favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="../../style.css">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head><body>
{HEADER_TMPL}
<main><div class="art-head"><div class="shell"><div class="crumb"><a href="/catrouter-hub/">首页</a> / <a href="/catrouter-hub/compare/">横向对比</a> / {esc(c["short"])}</div><h1>{esc(c["h1"])}</h1><p class="lede" style="margin-bottom:0">{esc(c["lede"])}</p><div class="art-meta"><span>横向对比</span><span>{esc(parse_model(c["models"][0])["vendor"])} × {esc(parse_model(c["models"][1])["vendor"])}</span><span>数据核对 {TODAY}</span></div></div></div><div class="art-body"><div class="shell">
{body}
</div></div></main>
{FOOTER_TMPL.format(date=TODAY)}
"""
    d = os.path.join(ROOT, "compare", slug)
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(html_doc)


def write_compare_index():
    items = ""
    for c in COMPARES:
        m0, m1 = parse_model(c["models"][0]), parse_model(c["models"][1])
        items += (
            f'<div class="calc" style="margin-bottom:12px"><h3 style="margin:0 0 6px"><a href="/catrouter-hub/compare/{c["slug"]}/">{esc(c["short"])}</a></h3>'
            f'<p style="margin:0 0 6px;color:var(--slate);font-size:13.5px">{esc(c["desc"])}</p>'
            f'<div class="art-meta" style="margin-top:4px"><span>{esc(m0["name"])}：{esc(m0["price"] or m0["kind"])}</span><span>{esc(m1["name"])}：{esc(m1["price"] or m1["kind"])}</span></div>'
            f'<p style="margin:8px 0 0"><a href="/catrouter-hub/compare/{c["slug"]}/">看对比 →</a></p></div>'
        )
    url = f"{SITE}/compare/"
    ld = [
        {"@context": "https://schema.org", "@type": "CollectionPage", "name": "模型横向对比", "url": url, "inLanguage": "zh-CN",
         "publisher": {"@type": "Organization", "name": BRAND},
         "hasPart": [{"@type": "TechArticle", "name": c["short"], "url": f"{SITE}/compare/{c['slug']}/"} for c in COMPARES]},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "首页", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": "横向对比", "item": url}]},
    ]
    doc = f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>模型横向对比：旗舰同台比价格、跑分与选型 | CatRouter</title>
<meta name="description" content="CatRouter 模型横向对比汇总：GPT-6.3 Astra vs Claude Opus 5.6、GPT-6.3 Astra vs Claude Fable 5.2、Claude Sonnet 5.6 vs Opus 5.6、GPT-6.2 Sol vs GPT-6.3 Astra，按价格、上下文、跑分口径给出选型建议。">
<link rel="canonical" href="{url}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="website"><meta property="og:title" content="模型横向对比：旗舰同台比价格、跑分与选型 | CatRouter">
<meta property="og:description" content="GPT-6.3 Astra、Claude Opus 5.6、Fable 5.2、Sonnet 5.6、GPT-6.2 Sol 横向对比：价格、上下文、跑分与选型建议。">
<meta property="og:url" content="{url}"><meta property="og:site_name" content="CatRouter 模型索引">
<meta property="og:image" content="{SITE}/og.png"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="../../favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="../../style.css">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head><body>
{HEADER_TMPL}
<main><div class="art-head"><div class="shell"><div class="crumb"><a href="/catrouter-hub/">首页</a> / 横向对比</div><h1>模型横向对比</h1><p class="lede" style="margin-bottom:0">同一套数据口径下把几组旗舰摆在一起：价格、上下文、跑分与什么时候选谁。</p></div></div><div class="art-body"><div class="shell">
{items}
<div class="rel"><h2>接着看</h2><a class="linkbtn" href="/catrouter-hub/">全部 37 个模型</a><a class="linkbtn" href="/catrouter-hub/price/">价格测算</a><a class="linkbtn" href="/catrouter-hub/guide/">怎么挑中转站</a></div>
</div></div></main>
{FOOTER_TMPL.format(date=TODAY)}
"""
    d = os.path.join(ROOT, "compare")
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(doc)


# ---------------------------------------------------------------- static pages
STATIC_PAGES = ["index.html", "guide/index.html", "price/index.html", "setup/index.html",
                "about/index.html", "gemini/index.html", "claude-opus-5-5/index.html"]


def upgrade_static_pages():
    for rel in STATIC_PAGES:
        path = os.path.join(ROOT, rel)
        s = open(path, encoding="utf-8").read()
        # dateModified
        def fix_ld(mo):
            try:
                arr = json.loads(mo.group(1))
            except Exception:
                return mo.group(0)
            items = arr if isinstance(arr, list) else [arr]
            for x in items:
                if x.get("@type") in ("TechArticle", "Article", "AboutPage"):
                    x["dateModified"] = TODAY
            return '<script type="application/ld+json">' + json.dumps(arr if isinstance(arr, list) else items[0], ensure_ascii=False) + "</script>"
        s = re.sub(r'<script type="application/ld\+json">(.*?)</script>', fix_ld, s, count=1)
        s = re.sub(r"内容更新：\d{4}-\d{2}-\d{2}", "内容更新：" + TODAY, s)
        s = re.sub(r"更新 \d{4}-\d{2}-\d{2}(</span>)", "更新 " + TODAY + r"\g<1>", s)
        s = re.sub(r"最后更新 \d{4}-\d{2}-\d{2}", "最后更新 " + TODAY, s)
        s = re.sub(r"数据核对：\d{4}-\d{2}-\d{2}", "数据核对：" + TODAY, s)
        # 页脚补 llms.txt 入口
        if "/catrouter-hub/llms.txt" not in s:
            if rel == "index.html":
                s = s.replace('<a href="https://github.com/catrouter-net/">GitHub 仓库</a>',
                              '<a href="https://github.com/catrouter-net/">GitHub 仓库</a><a href="llms.txt">llms.txt</a>', 1)
            else:
                s = s.replace('<a href="https://github.com/catrouter-net/">GitHub 仓库</a>',
                              '<a href="https://github.com/catrouter-net/">GitHub 仓库</a><a href="/catrouter-hub/llms.txt">llms.txt</a>', 1)
        open(path, "w", encoding="utf-8").write(s)


def upgrade_index_compare():
    path = os.path.join(ROOT, "index.html")
    s = open(path, encoding="utf-8").read()
    if 'id="compare"' not in s:
        links = "".join(
            f'<a class="linkbtn" href="/catrouter-hub/compare/{c["slug"]}/">{esc(c["short"])}</a>' for c in COMPARES
        )
        block = (
            '<section class="sec" id="compare"><div class="shell">\n'
            '<div class="sec-h"><h2>横向对比</h2><p>同价位或同定位的两款放在一起看：价格、跑分口径与选型建议</p></div>\n'
            f'<div class="rel" style="margin-top:0">{links}<a class="linkbtn" href="/catrouter-hub/compare/">全部对比 →</a></div>\n'
            '</div></section>\n'
        )
        anchor = '<section class="sec" id="models">'
        assert anchor in s
        s = s.replace(anchor, block + anchor, 1)
    # 页面内也可能残留旧的「更新 2026-xx」span，统一已在 static 里处理
    open(path, "w", encoding="utf-8").write(s)


# ---------------------------------------------------------------- llms.txt
def gen_llms(models):
    groups = {}
    for m in models:
        groups.setdefault(m["group"], []).append(m)

    lines = []
    lines.append("# CatRouter 模型索引（CatRouter Model Index）")
    lines.append("")
    lines.append(f"> {BRAND} 是面向国内开发者的 AI 模型中转 API：一个 API Key 调用 OpenAI、Anthropic、Google、DeepSeek、字节跳动等厂商的 {len(models)} 个模型，国内网络直连，支持 OpenAI 兼容协议与 Anthropic 原生协议。")
    lines.append(f"> 站点：{SITE}/ ｜ OpenAI 兼容 Base URL：{API_V1} ｜ Anthropic 原生 Base URL：{API_ROOT} ｜ 品牌与产品主页：{API_ROOT}")
    lines.append(f"> 最后更新：{TODAY}")
    lines.append("")
    lines.append("## 核心页面")
    lines.append(f"- [全部 {len(models)} 个模型索引]({SITE}/): 37 个模型的发布时间、上下文、跑分与单价对照，含选型助手与价格计算器")
    lines.append(f"- [横向对比]({SITE}/compare/): 旗舰两两对比，按价格、跑分口径给出选型建议")
    lines.append(f"- [怎么挑中转站]({SITE}/guide/): 五个能当场自己验证的判断指标")
    lines.append(f"- [价格测算]({SITE}/price/): 公开标价对照与月成本计算器")
    lines.append(f"- [三步接入]({SITE}/setup/): 两种协议写法与六个常见报错")
    lines.append(f"- [关于本站]({SITE}/about/): 数据来源与编辑说明")
    lines.append("")
    lines.append(f"## 模型（共 {len(models)} 个）")
    for g in GROUP_ORDER:
        ms = groups.get(g, [])
        if not ms:
            continue
        lines.append("")
        lines.append(f"### {g}（{len(ms)}）")
        for m in ms:
            bits = [f"模型 ID `{m['model_id']}`"]
            if m["release"]:
                bits.append(f"发布 {m['release']}")
            if m["context"]:
                bits.append(f"上下文 {m['context']}")
            if m["price"]:
                bits.append(f"价格 {m['price']}")
            lines.append(f"- [{m['name']}]({m['url']}): " + "；".join(bits) + f"。{m['summary']}")
    lines.append("")
    lines.append("## 横向对比页")
    for c in COMPARES:
        lines.append(f"- [{c['short']}]({SITE}/compare/{c['slug']}/): {c['desc']}")
    lines.append("")
    open(os.path.join(ROOT, "llms.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")

    # llms-full.txt：带 FAQ 的完整版
    full = []
    full.append(f"# CatRouter 模型索引 · 完整版（{len(models)} 个模型 + FAQ）")
    full.append("")
    full.append(f"> 站点 {SITE}/ ｜ OpenAI 兼容 {API_V1} ｜ Anthropic 原生 {API_ROOT} ｜ 更新 {TODAY}")
    full.append("")
    for g in GROUP_ORDER:
        ms = groups.get(g, [])
        if not ms:
            continue
        full.append(f"## {g}")
        full.append("")
        for m in ms:
            full.append(f"### {m['name']}")
            full.append(f"- 页面：{m['url']}")
            full.append(f"- 模型 ID：`{m['model_id']}` ｜ 厂商：{m['vendor']} ｜ 类型：{m['kind']}")
            if m["release"]:
                full.append(f"- 发布时间：{m['release']}")
            if m["context"]:
                full.append(f"- 上下文窗口：{m['context']}")
            if m["price"]:
                full.append(f"- 价格：{m['price']}")
            for k, v in m["params"].items():
                if k in ("发布时间", "上下文窗口", "价格"):
                    continue
                full.append(f"- {k}：{v}")
            if m["summary"]:
                full.append(f"- 简介：{m['summary']}")
            if m["faq"]:
                full.append("- 常见问题：")
                for q, a in m["faq"]:
                    full.append(f"  - Q：{q} A：{a}")
            full.append("")
    full.append("## 横向对比页")
    for c in COMPARES:
        full.append(f"### {c['short']}")
        full.append(f"- 页面：{SITE}/compare/{c['slug']}/")
        full.append(f"- 摘要：{c['lede']}")
        for q, a in c["faq"]:
            full.append(f"- Q：{q} A：{a}")
        full.append("")
    open(os.path.join(ROOT, "llms-full.txt"), "w", encoding="utf-8").write("\n".join(full) + "\n")


# ---------------------------------------------------------------- sitemap
def write_sitemap(models):
    urls = [("", "1.0"), ("guide/", "0.8"), ("compare/", "0.8")]
    for c in COMPARES:
        urls.append((f"compare/{c['slug']}/", "0.8"))
    for p, pr in [("claude-opus-5-5/", "0.8"), ("gemini/", "0.8"), ("price/", "0.8"), ("setup/", "0.8"), ("about/", "0.6")]:
        urls.append((p, pr))
    for m in models:
        urls.append((f"models/{m['slug']}/", "0.8"))
    out = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for p, pr in urls:
        out.append(f"<url><loc>{SITE}/{p}</loc><lastmod>{TODAY}</lastmod><priority>{pr}</priority></url>")
    out.append("</urlset>")
    open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write("\n".join(out) + "\n")


# ---------------------------------------------------------------- main
def main():
    slugs = model_slugs()
    models = [parse_model(x) for x in slugs]
    print(f"models: {len(models)}  date: {TODAY}")

    for x in slugs:
        upgrade_model_page(x)
    print("model pages upgraded")

    for c in COMPARES:
        write_compare_page(c)
    write_compare_index()
    print("compare pages written")

    upgrade_static_pages()
    upgrade_index_compare()
    print("static pages upgraded")

    models = [parse_model(x) for x in slugs]
    gen_llms(models)
    write_sitemap(models)
    print("llms.txt / llms-full.txt / sitemap.xml written")


if __name__ == "__main__":
    main()
