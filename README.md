# MineBBS Agent Automation

[![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![python: >=3.10](https://img.shields.io/badge/python-%3E%3D3.10-green.svg)](pyproject.toml)

在 AI Agent 浏览器会话里操作 MineBBS 资源站的封装与指南：打开资源页、读回现有简介、把草稿注入富文本编辑器、校验一致性、提交进复审、下载安装包、查看站内私信与审核回复。浏览器动作统一走 bu 平面（`aha_browser_use`）。

## 特性

- 公共浏览器会话收敛成一个客户端，导航、读表单、注入、校验、提交、下载各成一步。
- CLI 子命令对应标准流程，可直接在 Agent 单元格里按步调用，也能串成一条链跑完。
- 编辑器两层（可见层 + 隐藏字段）同步、读回比对，避免提交内容落空。
- 踩坑点按「现象 → 原因 → 处理」归档，见 [docs/troubleshooting.md](docs/troubleshooting.md)。

## 运行环境与依赖

### 一张表看清要准备什么

| 项目 | 要求 | 由谁提供 | 要不要自己准备 |
| --- | --- | --- | --- |
| Python | 3.10 及以上 | 运行环境 | 环境已带，无需单独装 |
| 浏览器平面（bu） | `aha_browser_use`，Agent 浏览器单元格内直接可用 | 运行环境 | 不来自 PyPI，环境自带 |
| 第三方运行时依赖 | 无，只用 Python 标准库 | — | `pip install -e .` 只做可编辑安装，不拉外部包 |
| 站点登录态 | 浏览器里已登录目标站点，会话通过反爬验证 | 本人接管完成 | 首次登录 / 验证码走下文「登录与接管」 |
| 可写目录 | 草稿、下载包、备份写到项目目录 | 项目目录 | 本地 `config.toml` 不入库，见 `.gitignore` |
| 桌面平面（cu） | 当前镜像不可用，项目不依赖 | — | 不要尝试，原因见 [docs/environment.md](docs/environment.md) |

### 环境要求说明

- **Python 版本**：3.10 及以上。代码只用标准库，不需要额外装运行时包。
- **浏览器平面**：所有网页动作走 bu 平面（`aha_browser_use`）。这个库由运行环境提供，不在公共包索引里，也不要自己去下载；在 Agent 浏览器单元格里直接导入即可。
- **登录会话**：浏览器里已经登录过目标站点。遇到登录墙或验证码时不要在聊天里发纯文本请求，按下文「登录与接管」把页面交本人完成。
- **产物落地**：草稿、下载的安装包、本地备份都放项目目录并纳入版本管理；运行时目录不保证持久，不要把关键文件放在易失层。
- **配置文件**：站点前缀、资源标识、草稿路径、下载文件名、超时集中在 `config.toml`（模板 `config.example.toml`）；CLI 缺省读它，命令行参数可覆盖。`config.toml` 是本地文件，不入库。
- **不支持的平面**：cu / mixed 桌面平面在当前 Linux 镜像被服务层挡下，不要按桌面 RPA 思路写坐标脚本。完整证据链见 [docs/environment.md](docs/environment.md)。

## 安装

本项目不依赖第三方 PyPI 包，`aha_browser_use` 由环境提供。需要以模块方式导入时，做一次可编辑安装：

```bash
pip install -e .
```

之后即可用命令行入口 `minebbs-automation`，或 `python -m minebbs_automation.cli`。

## 跑通前先检查

完整分步上手见 [docs/getting-started.md](docs/getting-started.md)。先确认浏览器能正常访问站点，再跑后面的命令。

**需要满足的状态**

- 浏览器是本人日常使用的正常环境，没挂远程调试、没被自动化会话接入；
- 已在该浏览器登录目标站点；
- 打开资源首页能读到正文，不弹 WAF 挑战、不报「环境正在被调试」。

**逐步核对**

| 步骤 | 正常结果 | 卡住时 |
| --- | --- | --- |
| `open` | 读到资源页正文，不是 WAF / 登录挑战页 | 被 WAF 判为调试环境：换不带自动化特征的正常浏览器 |
| `read` | 回显标题 / 副标题 / 价格 / 简介 | 登录态过期：走接管重新登录 |
| `inject` | 两层一致（`same` 为 true），小节 / 列表 / 代码块数量对得上 | 只改了可见层：按两层同步处理 |
| `submit` | 点提交后进入审核状态 | 表单校验报错：读回提示修正后再提交 |
| `verify` | 详情页结构与草稿一致 | 命中缓存：刷新后重新读取 |

## 快速开始

1. 复制 `config.example.toml` 为 `config.toml`，填入站点前缀与资源标识。
2. 按顺序调用子命令：开页 → 读表单 → 注入草稿 → 提交 → 核对。
3. 每步先观察再动作：导航后等页面稳定，读回字段确认内容与结构符合预期，再点提交。

```bash
# 配置写进 config.toml 后，不传地址时自动取配置派生地址
minebbs-automation open
minebbs-automation read
minebbs-automation inject --draft-file draft.html
minebbs-automation submit
minebbs-automation verify
```

需要覆盖时，把地址作为位置参数传入即可。

一条命令跑完整条链（默认只到注入校验，确认无误后再加 `--confirm-submit` 才会提交）：

```bash
# 只到注入校验，回显两层一致性与结构统计
minebbs-automation chain --draft-file draft.html

# 确认无误后真正提交进复审，并回详情页核对
minebbs-automation chain --draft-file draft.html --confirm-submit
```

## 命令参考

| 子命令 | 作用 | 参数（均可选，缺省取配置） |
| --- | --- | --- |
| `open` | 打开详情页并读正文，标注页面类型（normal / login / waf_challenge） | `url` |
| `read` | 读回编辑页标题 / 副标题 / 价格 / 正文 | `url` |
| `inject` | 草稿写回编辑器，读回小节、列表、代码块数量与一致性 | `url`, `--draft-file` |
| `submit` | 在编辑页定位提交按钮并点击 | `url` |
| `verify` | 回详情页核对正文渲染结构 | 无 |
| `download` | 复用会话下载安装包 / 附件 | `url`, `filename` |
| `chain` | 一键串联：开页 → 读表单 → 注入校验 → 提交核对 | `edit_url`, `--draft-file`, `--confirm-submit` |
| `doctor` | 检查 Python 版本、bu 平面、配置完整性与会话附着状态 | 无 |
| `translate` | 把当前页面常见英文界面文案汉化显示（不改表单值、不碰密码框） | 无 |

除 `--confirm-submit` 外，地址、草稿路径、下载文件名不传时都回退到 `config.toml`；位置参数可覆盖对应配置。`--config` 可指定其他配置文件路径。

`inject` 返回里的 `same` 表示可见层与隐藏字段内容一致；`title / tag / price` 用于确认其余字段未被改动。

## 核心约定

### 编辑器有两层，必须同步

资源简介用的是富文本编辑器（Froala 类）：

- 可见层：`.fr-element`，用户看到的那一块。
- 隐藏字段：`textarea[name="description_html"]`，真正随表单提交的内容。

注入草稿时两层都要写，派发 `input` 事件、失焦，再读回比对。只改可见层会导致提交内容落空。可见层 `innerHTML` 会被浏览器规范化，隐藏字段回写规范化后的结果再比对，避免草稿格式差异让 `same` 误报为不一致。

### 浏览器侧脚本只能同步取值

`bu.js()` 只返回同步结果，不要在注入脚本里用 `Promise.then`、`async/await` 或异步 `fetch`；拿不到的结果拆成多次同步调用。

### HTML 注入用占位符拼接

整段 HTML 先经 `json.dumps` 转义再插进脚本，避免 f-string 大括号与 HTML 转义冲突。具体实现见 [`src/minebbs_automation/client.py`](src/minebbs_automation/client.py)。

## 登录与接管（遇登录墙 / 验证码）

### 什么时候算阻塞

只有目标内容确实被登录、验证码或身份校验拦住时才算阻塞；页面内容仍可读就属于被动状态，继续操作即可。

### 通过方式：浏览器接管，由本人在标签页里完成

登录、扫码、滑块 / 验证码、身份校验这类步骤，统一走浏览器控制交接，由本人在当前标签页里完成：

1. 把浏览器切到前台，停在登录 / 校验那个标签页，不要关掉它去找别的入口。
2. 发起浏览器控制交接（browserControl），把前台页面交给本人。交接信息里写明站点、具体要做哪一步、完成后交回。
3. 本人在交过来的这个标签页里操作：登录账号、滑滑块、点确认、输验证码，做完把控制权交回。
4. 控制权交还后，用全新的观察重新读页面，确认阻塞已消失、能读到正文，再继续后续步骤；不要复用交接前的节点引用。

登录是进编辑页、取附件的硬性前置；没完成就停在接管这一步，不绕过登录。账号密码只在本人接管的页面里输入，不进聊天记录和代码配置。

### 这种方式能通过到哪一步

- **能通过**：登录墙、扫码登录、普通滑块 / 图形验证码、身份校验——这些由本人在接管页面里完成即可通过。
- **解决不了**：页面持续报「当前环境正在被调试 / 客户端异常」，是浏览器被指纹识别出调试、自动化特征，接管点确认也过不去；这属于环境问题，需要换一个不带调试 / 自动化特征的正常浏览器，见 [docs/troubleshooting.md](docs/troubleshooting.md) 第 1 条。

## 目录结构

```
minebbs-agent-automation/
├── README.md
├── CONTRIBUTING.md
├── LICENSE
├── pyproject.toml
├── requirements.txt
├── config.example.toml
├── src/minebbs_automation/
│   ├── __init__.py
│   ├── client.py      # 浏览器会话封装
│   ├── config.py      # config.toml 加载与地址派生
│   ├── translate.py   # 页面文本汉化辅助
│   └── cli.py          # 子命令入口
├── examples/
│   ├── 01_open_page.py
│   ├── 02_read_form.py
│   ├── 03_inject_draft.py
│   ├── 04_submit_verify.py
│   ├── 05_download_asset.py
│   └── 06_translate_page.py
└── docs/
    ├── getting-started.md   # 分步上手教程
    ├── environment.md       # 运行环境、平面边界与本镜像限制
    └── troubleshooting.md  # 现象 → 原因 → 处理
```

## 排查

- 环境边界、平面裁剪证据、和其他自动化环境的对照，见 [docs/environment.md](docs/environment.md)。
- 反爬拦截、会话失配、注入落空、同步取值限制、环境重置回滚、附件 403 等具体现象与处理，见 [docs/troubleshooting.md](docs/troubleshooting.md)。

## 贡献

参与改进前请看 [CONTRIBUTING.md](CONTRIBUTING.md)，里面有本地开发、自测和提交约定。

## License

MIT，见 [LICENSE](LICENSE)。
