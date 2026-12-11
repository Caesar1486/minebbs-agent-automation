"""命令行入口。

在 Agent 浏览器单元格内运行，bu 平面由环境提供。子命令对应标准流程里的一步：

    open      打开资源详情页并读正文
    read      打开编辑页，读回现有字段与正文
    inject    把草稿文件写回编辑器，读回结构与一致性校验
    submit    在当前编辑页点击提交
    verify    回详情页核对正文渲染结构
    download  复用会话下载安装包 / 附件
    chain     一键串联：开页 → 读表单 → 注入校验 →（可选）提交核对

配置默认读当前目录 ``config.toml``，可用 ``--config`` 指定。缺省的地址、草稿路径、
下载文件名都回退到配置，命令行参数可以覆盖。

示例：
    python -m minebbs_automation.cli read
    python -m minebbs_automation.cli inject --draft-file draft.html
    python -m minebbs_automation.cli submit
    python -m minebbs_automation.cli chain --draft-file draft.html --confirm-submit
"""

from __future__ import annotations

import argparse
import json
import platform
import sys
from pathlib import Path
from typing import Any

from .client import MineBBSClient
from .config import load_config
from .translate import apply_translation


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="minebbs-automation",
        description="在 Agent 浏览器会话里操作 MineBBS 资源站的命令行封装。",
    )
    parser.add_argument(
        "--config",
        help="配置文件路径，默认当前目录下的 config.toml",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_open = sub.add_parser("open", help="打开资源详情页并读正文")
    p_open.add_argument("url", nargs="?", help="资源详情页地址；缺省取配置派生地址")

    p_read = sub.add_parser("read", help="读回编辑页现有字段与正文")
    p_read.add_argument("url", nargs="?", help="资源编辑页地址；缺省取配置派生地址")

    p_inject = sub.add_parser("inject", help="注入草稿并校验两层一致性")
    p_inject.add_argument("url", nargs="?", help="资源编辑页地址；缺省取配置派生地址")
    p_inject.add_argument("--draft-file", help="本地 HTML 草稿文件路径；缺省取配置")

    p_submit = sub.add_parser("submit", help="在编辑页点击提交")
    p_submit.add_argument("url", nargs="?", help="资源编辑页地址；缺省取配置派生地址")

    sub.add_parser("verify", help="回详情页核对正文渲染结构")

    p_dl = sub.add_parser("download", help="复用会话下载资源 / 附件")
    p_dl.add_argument("url", nargs="?", help="下载入口或附件直链；缺省取配置派生地址")
    p_dl.add_argument("filename", nargs="?", help="保存文件名；缺省取配置")

    p_chain = sub.add_parser(
        "chain", help="一键串联：开页 → 读表单 → 注入校验 →（可选）提交核对"
    )
    p_chain.add_argument("edit_url", nargs="?", help="资源编辑页地址；缺省取配置派生地址")
    p_chain.add_argument("--draft-file", help="本地 HTML 草稿文件路径；缺省取配置")
    p_chain.add_argument(
        "--confirm-submit",
        action="store_true",
        help="带上才会真正提交进复审；不带则只到注入校验",
    )

    sub.add_parser("doctor", help="检查环境、配置与浏览器会话是否适配当前运行环境")

    sub.add_parser("translate", help="把当前页面常见英文界面文案汉化显示（不改表单值）")

    return parser


def _load_bu() -> Any:
    """延迟导入 bu 平面；不可用时返回 None，由调用方给出明确提示。"""
    try:
        import aha_browser_use as bu  # type: ignore
        return bu
    except ImportError:
        return None


def _read_draft(draft_path: str) -> str | None:
    """读取草稿文件；缺失时打印明确提示并返回 None。"""
    path = Path(draft_path)
    if not path.exists():
        print(f"草稿文件不存在：{draft_path}", file=sys.stderr)
        return None
    return path.read_text(encoding="utf-8")


def _print(payload: object) -> None:
    print(json.dumps(payload, ensure_ascii=False, indent=2))


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    cfg = load_config(args.config)
    missing = cfg.missing()

    bu = _load_bu()

    if args.command == "doctor":
        report: dict[str, Any] = {
            "python": platform.python_version(),
            "bu": "available" if bu else "unavailable",
            "config_missing": missing,
        }
        if bu is not None:
            try:
                report["session"] = MineBBSClient(bu, timeout=cfg.wait_timeout).session_status()
            except Exception as exc:  # 会话附着失败时回读错误，不吞成空白
                report["session"] = {"error": str(exc)}
        _print(report)
        return 0

    if args.command == "translate":
        if bu is None:
            print(
                "bu 平面不可用：请在 Agent 浏览器会话内运行；当前环境缺少 aha_browser_use。",
                file=sys.stderr,
            )
            return 3
        _print(apply_translation(bu))
        return 0

    if missing:
        print(
            "配置不完整：缺少 " + "、".join(missing) + "，请在 config.toml 填写后再跑。",
            file=sys.stderr,
        )
        return 2

    if bu is None:
        print(
            "bu 平面不可用：请在 Agent 浏览器会话内运行；当前环境缺少 aha_browser_use。",
            file=sys.stderr,
        )
        return 3

    client = MineBBSClient(bu, timeout=cfg.wait_timeout)

    if args.command == "open":
        _print(client.open_page(args.url or cfg.detail_url))
        return 0

    if args.command == "read":
        snap = client.read_form(args.url or cfg.edit_url)
        _print(
            {
                "title": snap.title,
                "tag": snap.tag,
                "price": snap.price,
                "html": snap.html,
            }
        )
        return 0

    if args.command == "inject":
        draft_path = args.draft_file or cfg.draft_file
        draft = _read_draft(draft_path)
        if draft is None:
            return 2
        _print(client.inject_draft(args.url or cfg.edit_url, draft))
        return 0

    if args.command == "submit":
        client.open_page(args.url or cfg.edit_url)
        _print({"status": client.submit()})
        return 0

    if args.command == "verify":
        _print(client.verify())
        return 0

    if args.command == "download":
        _print(
            client.download(
                args.url or cfg.download_url,
                args.filename or cfg.download_filename,
            )
        )
        return 0

    if args.command == "chain":
        edit_url = args.edit_url or cfg.edit_url
        client.open_page(edit_url)
        snap = client.read_form(edit_url)
        report: dict[str, object] = {
            "before": {
                "title": snap.title,
                "tag": snap.tag,
                "price": snap.price,
                "html_len": len(snap.html),
            },
        }
        draft_path = args.draft_file or cfg.draft_file
        if draft_path:
            draft = _read_draft(draft_path)
            if draft is None:
                return 2
            report["inject"] = client.inject_draft(edit_url, draft)
        if args.confirm_submit:
            report["submit"] = client.submit()
            report["verify"] = client.verify()
        else:
            report["submit"] = "skipped（未带 --confirm-submit，未提交）"
        _print(report)
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
