# 贡献指南

感谢愿意参与改进这个项目。下面是本地开发、自测和提交改动时需要知道的约定。

## 本地开发

1. 克隆仓库后做一次可编辑安装：

   ```bash
   pip install -e .
   ```

2. 确认入口可用：

   ```bash
   python -m minebbs_automation.cli --help
   ```

3. 环境要求：Python 3.10 及以上；浏览器平面（`aha_browser_use`）由运行环境提供，不在公共包索引里，项目本身不依赖第三方运行时包。

## 代码约定

- **选择器集中管理**：编辑页字段、编辑器节点的选择器放在 `src/minebbs_automation/client.py`，站点改版时只改一处。
- **页面脚本保持同步**：`bu.js()` 只返回同步结果，不要在注入脚本里用 `Promise.then`、`async/await` 或异步 `fetch`。
- **先观察再动作**：导航后等页面稳定，读回字段确认结构符合预期再提交；按钮按文案 + 表单内 `submit` 定位，不写死视口坐标。
- **两层同步**：富文本编辑器的可见层 `.fr-element` 和隐藏字段 `textarea[name="description_html"]` 都要写，派发 `input` 事件并失焦。

## 自测清单

提交前至少跑过：

```bash
python -m py_compile src/minebbs_automation/*.py examples/*.py
python -m minebbs_automation.cli --help
```

涉及配置加载时，改一份临时 `config.toml` 确认派生地址、草稿路径、下载文件名和超时读取正确。

## 提交改动

- 本地 `config.toml`、草稿、下载包、截图和备份不纳入版本管理，`.gitignore` 已默认排除。
- 不要在代码、提交信息或日志里留下账号、会话凭据、一次性验证码等内容。
- 新增子命令时，记得同步三处：`cli.py` 注册解析、README 命令参考表、`examples/` 里的对应示例。

## 提 PR

1. Fork 仓库，在独立分支上改动。
2. 自测通过后，PR 描述里写清改了什么、对应现象，以及验证结果（编译、解析、实际页面操作）。
3. 涉及外部提交、发布等动作的改动，单独说明影响范围。
