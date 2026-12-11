"""MineBBS 浏览器会话封装。

所有操作都跑在 Agent 浏览器单元格内，通过 bu 平面（aha_browser_use）执行。
本模块把导航、读表单、注入草稿、校验、提交、下载这些重复动作收敛成一组方法，
examples/ 与 CLI 只负责传参和展示结果。
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any


# 编辑页字段选择器，集中在这里，站点改版时只需改一处。
SELECTORS = {
    "title": "input[name=title]",
    "tag": "input[name=tag_line]",
    "price": "input[name=mjrcp_price]",
    "body": "textarea[name=description_html]",
    "editor": ".fr-element",
}

READ_FORM_SCRIPT = """(() => ({
  title:  (document.querySelector('input[name=title]')  || {}).value || '',
  tag:    (document.querySelector('input[name=tag_line]') || {}).value || '',
  price:  (document.querySelector('input[name=mjrcp_price]') || {}).value || '',
  html:   (document.querySelector('textarea[name=description_html]') || {}).value || ''
}))()"""

INJECT_SCRIPT = """(() => {
  const el = document.querySelectorAll('.fr-element')[0];
  const ta = document.querySelector('textarea[name=description_html]');
  if (!el || !ta) return JSON.stringify({ error: 'NO_EDITOR' });
  el.innerHTML = __HTML__;
  ta.value = el.innerHTML;
  el.dispatchEvent(new Event('input', { bubbles: true }));
  el.blur();
  return JSON.stringify({
    len: el.innerHTML.length,
    h3: el.querySelectorAll('h3').length,
    ul: el.querySelectorAll('ul').length,
    ol: el.querySelectorAll('ol').length,
    pre: el.querySelectorAll('pre').length,
    same: el.innerHTML === ta.value,
    title: (document.querySelector('input[name=title]') || {}).value || '',
    tag: (document.querySelector('input[name=tag_line]') || {}).value || '',
    price: (document.querySelector('input[name=mjrcp_price]') || {}).value || ''
  });
})()"""

SUBMIT_SCRIPT = """(() => {
  const ta = document.querySelector('textarea[name=description_html]');
  if (!ta) return 'NO_TEXTAREA';
  const form = ta.closest('form');
  if (!form) return 'NO_FORM';
  const btn = Array.from(form.querySelectorAll('button[type=submit]'))
    .find((x) => (x.innerText || '').trim() === '提交');
  if (!btn) return 'NO_SUBMIT_BUTTON';
  btn.click();
  return 'SUBMITTED';
})()"""

VERIFY_SCRIPT = """(() => ({
  url: location.href,
  review: document.body.innerText.includes('审核中'),
  h3: document.querySelectorAll('.resource-description h3, .bbWrapper h3').length,
  ul: document.querySelectorAll('.resource-description ul, .bbWrapper ul').length,
  ol: document.querySelectorAll('.resource-description ol, .bbWrapper ol').length,
  pre: document.querySelectorAll('.resource-description pre, .bbWrapper pre').length
}))()"""


@dataclass
class FormSnapshot:
    """编辑页读回的字段与正文结构。"""

    title: str = ""
    tag: str = ""
    price: str = ""
    html: str = ""
    stats: dict[str, Any] = field(default_factory=dict)


class MineBBSClient:
    """对一个已登录 bu 会话的薄封装。"""

    def __init__(self, bu: Any, timeout: int = 8) -> None:
        self._bu = bu
        self._timeout = timeout

    # --- 导航与读取 ---

    @staticmethod
    def _classify(text: str) -> str:
        """按页面文本判断类型：waf_challenge / login / normal。"""
        t = text or ""
        if any(k in t for k in ("客户端异常", "合法用户", "正在被调试", "安全检测", "雷池")):
            return "waf_challenge"
        if any(k in t for k in ("登录", "验证码", "扫码")):
            return "login"
        return "normal"

    def open_page(self, url: str) -> dict[str, Any]:
        """打开资源详情页并等待稳定，返回正文与页面类型。"""
        self._bu.navigate(url)
        self._bu.wait_for_load(timeout=self._timeout)
        text = self._bu.get_page_text(max_chars=1000)
        return {"text": text, "page_kind": self._classify(text)}

    def read_form(self, edit_url: str) -> FormSnapshot:
        """打开编辑页，读回标题 / 副标题 / 价格 / 现有正文。"""
        self._bu.navigate(edit_url)
        self._bu.wait_for_load(timeout=self._timeout)
        raw = self._bu.js(READ_FORM_SCRIPT)
        data = _loads(raw)
        return FormSnapshot(
            title=data.get("title", ""),
            tag=data.get("tag", ""),
            price=data.get("price", ""),
            html=data.get("html", ""),
        )

    # --- 注入与校验 ---

    def inject_draft(self, edit_url: str, draft_html: str) -> dict[str, Any]:
        """把草稿写回编辑器两层，读回结构与一致性，返回校验结果。"""
        self._bu.navigate(edit_url)
        self._bu.wait_for_load(timeout=self._timeout)
        script = INJECT_SCRIPT.replace("__HTML__", json.dumps(draft_html))
        return _loads(self._bu.js(script))

    # --- 提交与核对 ---

    def submit(self) -> str:
        """在当前编辑页定位提交按钮并点击，返回动作状态。"""
        return self._bu.js(SUBMIT_SCRIPT)

    def verify(self) -> dict[str, Any]:
        """回到详情页后核对正文小节与列表渲染结构。"""
        self._bu.wait_for_load(timeout=self._timeout)
        return _loads(self._bu.js(VERIFY_SCRIPT))

    # --- 下载 ---

    def download(self, url: str, filename: str) -> dict[str, Any]:
        """复用当前会话下载资源安装包或附件。"""
        record = self._bu.download(url, filename=filename, timeout=30) or {}
        return {"path": record.get("path"), "bytes": record.get("bytes")}

    # --- 会话自检 ---

    def session_status(self) -> dict[str, Any]:
        """返回当前标签页与页面信息，用于判断会话是否附着正常。"""
        tabs = self._bu.list_tabs()
        info = self._bu.page_info()
        return {"tabs": len(tabs), "url": info.get("url"), "title": info.get("title")}


def _loads(value: Any) -> dict[str, Any]:
    """兼容 bu.js 返回 JSON 字符串或已解析对象。"""
    if isinstance(value, dict):
        return value
    if not value:
        return {}
    try:
        return json.loads(value)
    except (TypeError, ValueError):
        return {"raw": value}
