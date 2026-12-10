# MineBBS Agent Automation

[![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![python: >=3.10](https://img.shields.io/badge/python-%3E%3D3.10-green.svg)](pyproject.toml)

在 AI Agent 浏览器会话里操作 MineBBS 资源站的封装与指南：打开资源页、读回现有简介、把草稿注入富文本编辑器、校验一致性、提交进复审、下载安装包、查看站内私信与审核回复。浏览器动作统一走 bu 平面（`aha_browser_use`）。

## 特性

- 公共浏览器会话收敛成一个客户端，导航、读表单、注入、校验、提交、下载各成一步。
- CLI 子命令对应标准流程，可直接在 Agent 单元格里按步调用，也能串成一条链跑完。
- 编辑器两层（可见层 + 隐藏字段）同步、读回比对，避免提交内容落空。
- 踩坑点按「现象 → 原因 → 处理」归档，见 [docs/troubleshooting.md](docs/troubleshooting.md)。

## 前置条件

- 运行环境提供 bu 浏览器平面，会话已通过站点反爬验证。
- 本人已在浏览器里登录过站点；首次登录或遇到验证码时走登录接管流程（见下文「登录与接管」）。
- Python 3.10 及以上。

## 安装

本项目不依赖第三方 PyPI 包，`aha_browser_use` 由环境提供。需要以模块方式导入时，做一次可编辑安装：

```bash
pip install -e .
```

之后即可用命令行入口 `minebbs-automation`，或 `python -m minebbs_automation.cli`。

## 快速开始

1. 复制 `config.example.toml` 为 `config.toml`，填入站点前缀与资源标识。
2. 按顺序调用子命令：开页 → 读表单 → 注入草稿 → 提交 → 核对。
3. 每步先观察再动作：导航后等页面稳定，读回字段确认内容与结构符合预期，再点提交。

```bash
# 打开详情页，读正文
minebbs-automation open "https://<site>/resources/<slug.id>/"

# 读回编辑页现有字段与正文
minebbs-automation read "https://<site>/resources/<slug.id>/edit"

# 注入本地草稿，读回结构与两层一致性
minebbs-automation inject "https://<site>/resources/<slug.id>/edit" draft.html

# 提交并回详情页核对
minebbs-automation submit "https://<site>/resources/<slug.id>/edit"
minebbs-automation verify
```

## 命令参考

| 子命令 | 作用 | 参数 |
| --- | --- | --- |
| `open` | 打开详情页并读正文 | `url` |
| `read` | 读回编辑页标题 / 副标题 / 价格 / 正文 | `url` |
| `inject` | 草稿写回编辑器，读回小节、列表、代码块数量与一致性 | `url`, `draft_file` |
| `submit` | 在编辑页定位提交按钮并点击 | `url` |
| `verify` | 回详情页核对正文渲染结构 | 无 |
| `download` | 复用会话下载安装包 / 附件 | `url`, `filename` |

`inject` 返回里的 `same` 表示可见层与隐藏字段内容一致；`title / tag / price` 用于确认其余字段未被改动。

## 核心约定

### 编辑器有两层，必须同步

资源简介用的是富文本编辑器（Froala 类）：

- 可见层：`.fr-element`，用户看到的那一块。
- 隐藏字段：`textarea[name="description_html"]`，真正随表单提交的内容。

注入草稿时两层都要写，派发 `input` 事件、失焦，再读回比对。只改可见层会导致提交内容落空。

### 浏览器侧脚本只能同步取值

`bu.js()` 只返回同步结果，不要在注入脚本里用 `Promise.then`、`async/await` 或异步 `fetch`；拿不到的结果拆成多次同步调用。

### HTML 注入用占位符拼接

整段 HTML 先经 `json.dumps` 转义再插进脚本，避免 f-string 大括号与 HTML 转义冲突。具体实现见 [`src/minebbs_automation/client.py`](src/minebbs_automation/client.py)。

## 登录与接管（遇登录墙 / 验证码）

只有当目标内容确实被登录、验证码或身份校验拦住时才算阻塞；页面内容仍可读就属于被动状态，继续操作即可。

阻塞时按顺序处理：

1. 把浏览器切到前台，停在登录 / 校验那个标签页，不要关掉它去找别的入口。
2. 调用接管动作（浏览器控制类交接），把页面交给本人完成登录或验证码。
3. 控制权交还后，用全新的观察重新读页面，确认阻塞已消失，再继续后续步骤。

## 目录结构

```
minebbs-agent-automation/
├── README.md
├── LICENSE
├── pyproject.toml
├── requirements.txt
├── config.example.toml
├── src/minebbs_automation/
│   ├── __init__.py
│   ├── client.py      # 浏览器会话封装
│   └── cli.py          # 子命令入口
├── examples/
│   ├── 01_open_page.py
│   ├── 02_read_form.py
│   ├── 03_inject_draft.py
│   ├── 04_submit_verify.py
│   └── 05_download_asset.py
└── docs/
    └── troubleshooting.md
```

## 排查

常见坑点（反爬拦截、会话失配、注入落空、同步取值限制、环境重置回滚、cu 平面不可用、403 等）见 [docs/troubleshooting.md](docs/troubleshooting.md)。

## License

MIT，见 [LICENSE](LICENSE)。署名与版权行填你自己的信息即可。
