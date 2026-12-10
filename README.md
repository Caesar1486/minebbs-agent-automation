# MineBBS Agent Automation

面向 **AI Agent 浏览器自动化** 的一套操作 MineBBS 资源站的指南与可复用片段：打开资源页、读取现有简介、把草稿注入富文本编辑器、读回校验、提交进复审、下载安装包、查看站内私信与审核回复。

> 本仓库只包含**通用流程与示例**，不包含任何账号、Cookie、Token、个人标识。示例中的资源地址均为占位符，使用时替换成你自己的资源。

---

## 1. 这个项目能做什么

- 在已登录的浏览器会话里打开任意资源详情页 / 编辑页。
- 读取现有正文描述，作为改写的事实依据（不臆造功能与默认值）。
- 把整理好的 HTML 草稿写回编辑器的可见层与隐藏字段，并做一致性校验。
- 定位表单提交按钮，提交后回到详情页核对渲染结构。
- 下载资源安装包、读取站内私信 / 提醒页里的审核意见。

## 2. 前置条件

- 运行环境提供 **bu 浏览器平面**（`aha_browser_use`），会话已通过站点的反爬验证。
- 你本人已经在浏览器里登录过站点；首次登录或遇到验证码时走「登录接管」流程（见 [§6](#6-登录与接管遇登录墙--验证码)）。
- 能用一段在 Agent 浏览器单元格内执行的 Python 代码调用 `bu` 接口。

> 桌面控制（cu）平面在部分运行镜像里被裁剪或后端未挂载，本项目**不依赖**它。相关坑点见 [docs/troubleshooting.md](docs/troubleshooting.md)。

## 3. 快速开始（交给 AI 也能照着跑）

1. 把本仓库链接交给 Agent，让它先读完本 README 与 `examples/` 下的片段。
2. 在浏览器单元格里 `import aha_browser_use as bu`。
3. 按 `examples/` 的编号顺序执行：开页 → 读编辑表单 → 注入草稿 → 校验 → 提交 → 回读详情页。
4. 每一步都先观察再动作：导航后等待页面稳定，读回字段确认内容与结构符合预期，再点提交。

最小可用骨架：

```python
import aha_browser_use as bu

bu.navigate("https://<site>/resources/<slug.id>/")
bu.wait_for_load(timeout=8)
print(bu.get_page_text(max_chars=500))
```

## 4. 核心约定

### 4.1 编辑器有两层，必须同步

资源简介用的是富文本编辑器（Froala 类）：

- 可见层：`.fr-element`（用户看到的那一块）。
- 隐藏字段：`textarea[name="description_html"]`（真正随表单提交的内容）。

注入草稿时**两层都要写**，并派发 `input` 事件、失焦，再读回比对两者是否一致。只改可见层会导致提交内容落空。

### 4.2 字段与按钮

- 标题：`input[name="title"]`
- 副标题：`input[name="tag_line"]`
- 价格：`input[name="mjrcp_price"]`
- 正文：`textarea[name="description_html"]`
- 提交按钮：表单内 `button[type="submit"]`，文案通常为「提交」；按文案在当前表单内定位，不要写死坐标。

### 4.3 JS 只能同步取值

浏览器侧的 `bu.js()` 只返回同步结果，**不要**在注入脚本里用 `Promise.then`、`async/await` 或异步 `fetch`。需要异步拿不到的结果，拆成多次同步调用。

### 4.4 HTML 注入用占位符拼接

把整段 HTML 通过 `json.dumps` 转义后再插进脚本，避免 f-string 大括号与 HTML 转义冲突：

```python
import json

script = """(() => {
  const el = document.querySelectorAll('.fr-element')[0];
  const ta = document.querySelector('textarea[name=description_html]');
  el.innerHTML = __HTML__;
  ta.value = __HTML__;
  el.dispatchEvent(new Event('input', { bubbles: true }));
  el.blur();
  return JSON.stringify({ same: el.innerHTML === ta.value });
})()"""

bu.js(script.replace("__HTML__", json.dumps(draft_html)))
```

## 5. 标准操作流程

### 5.1 打开资源页并读取

见 [`examples/01_open_page.py`](examples/01_open_page.py)。导航后先 `wait_for_load`，再用 `get_page_text` 或 `extract_content` 读正文，不要靠截图 OCR 认事实。

### 5.2 读取编辑页现有简介

见 [`examples/03_read_edit_form.py`](examples/03_read_edit_form.py)。先把标题、副标题、价格、现有正文读回来，确认字段当前值；改写只动正文，标题 / 副标题 / 价格 / 标签保持原样。

### 5.3 注入草稿并校验

见 [`examples/04_inject_draft.py`](examples/04_inject_draft.py)。写回两层后读回：长度、小节数、列表 / 代码块数量、两层一致性，以及标题 / 副标题 / 价格未被改动。

### 5.4 提交并核对

见 [`examples/05_submit_verify.py`](examples/05_submit_verify.py)。点提交后等待跳回资源详情页，核对正文小节与列表渲染正常。提交后页面提示「内容正在审核中，当前仅自己可见」属于**正常状态**，不是失败。

### 5.5 下载安装包 / 读私信

见 [`examples/06_download_asset.py`](examples/06_download_asset.py)。下载复用当前登录会话；附件直链在无会话时可能返回 403，属正常限制。

## 6. 登录与接管（遇登录墙 / 验证码）

判断标准：只有当目标内容确实被登录、验证码或身份校验拦住时才算阻塞；若页面内容仍可读，属于被动状态，继续操作即可。

阻塞时按顺序处理：

1. 把浏览器切到前台，停在登录 / 校验那个标签页，不要关掉它去找别的入口。
2. 调用接管动作（浏览器控制类交接），把页面交给本人完成登录或验证码。
3. 控制权交还后，用全新的观察重新读页面，确认阻塞已消失，再继续后续步骤。

不要在文本里索要或填写密码、验证码、Cookie；凭据只存在于浏览器会话内，不写进仓库、日志或交付物。

## 7. 隐私与安全（硬性要求）

- 仓库内**不提交**账号、密码、XUID / UID、Cookie、Token、API Key、邮箱、真实姓名、昵称等个人标识。
- 所有示例地址、ID、文案一律用占位符；真实数据只在浏览器会话内临时使用。
- 不上传运行时备份、垫片脚本、私有配置、本地截图与临时文件（见 `.gitignore`）。
- 涉及外部写入（提交、发布、改权限、发消息）前，先确认目标与范围，避免误操作。

## 8. 目录结构

```
minebbs-agent-automation/
├── README.md
├── LICENSE
├── .gitignore
├── examples/
│   ├── 01_open_page.py
│   ├── 03_read_edit_form.py
│   ├── 04_inject_draft.py
│   ├── 05_submit_verify.py
│   └── 06_download_asset.py
└── docs/
    └── troubleshooting.md
```

## 9. License

MIT，见 [LICENSE](LICENSE)。署名与版权行请填你自己的信息，不要照搬他人标识。
