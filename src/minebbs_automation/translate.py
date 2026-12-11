"""页面文本汉化辅助。

在已打开的页面里注入一段只读脚本，把常见英文注册 / 登录界面的文案
按词典替换成中文显示。只改展示文本，不读写表单值，不碰密码框、
不保存凭据、不参与登录授权。

适用场景：接入第三方浏览器服务时，看不懂英文界面，先用这个模块把
按钮、标签、提示翻成中文便于本人操作。它不改变浏览器指纹和网络环境，
也不能帮助通过任何人机校验。
"""

from __future import annotations

import json
from typing import Any

# 英文原文（小写归一化后精确匹配）→ 中文。只收界面固定文案，不翻译正文。
TRANSLATION_DICT: dict[str, str] = {
    "sign up": "注册账号",
    "create your account": "创建账号",
    "sign in": "登录",
    "log in": "登录",
    "continue with github": "使用 GitHub 继续",
    "continue with google": "使用 Google 继续",
    "continue with": "继续使用",
    "email address": "邮箱",
    "email": "邮箱",
    "password": "密码",
    "first name": "名",
    "last name": "姓",
    "username": "用户名",
    "phone": "手机号",
    "continue": "继续",
    "start free": "免费开始",
    "start free forever": "永久免费开始",
    "free forever": "永久免费",
    "no credit card": "无需信用卡",
    "have an account?": "已有账号？",
    "forgot password?": "忘记密码？",
    "remember me": "记住我",
    "or": "或",
    "authorize browsercat": "授权 BrowserCat",
    "authorize application": "授权应用",
    "authorize": "授权",
    "cancel": "取消",
    "verify": "验证",
    "verification": "验证",
    "api key": "API 密钥",
    "dashboard": "控制台",
    "session": "会话",
    "sessions": "会话",
    "browser": "浏览器",
    "connect": "连接",
    "settings": "设置",
    "sign out": "退出登录",
    "welcome": "欢迎",
    "welcome back": "欢迎回来",
    "terms of service": "服务条款",
    "privacy policy": "隐私政策",
    "send verification email": "发送验证邮件",
    "resend": "重新发送",
    "resend code": "重发验证码",
    "submit": "提交",
    "save": "保存",
    "next": "下一步",
    "back": "返回",
    "ok": "确定",
    "loading": "加载中",
}

TRANSLATE_SCRIPT = """(() => {
  const DICT = __DICT__;
  const norm = (s) => (s || '').trim().toLowerCase();
  let hits = 0;

  const mapText = (raw) => {
    const zh = DICT[norm(raw)];
    return zh || null;
  };

  const SKIP = new Set(['SCRIPT', 'STYLE', 'INPUT', 'TEXTAREA', 'NOSCRIPT', 'CODE']);

  function walk(node) {
    if (node.nodeType === Node.TEXT_NODE) {
      const t = node.nodeValue;
      if (!t || !t.trim()) return;
      const zh = mapText(t);
      if (zh) { node.nodeValue = zh; hits++; }
      return;
    }
    if (node.nodeType !== Node.ELEMENT_NODE) return;
    if (SKIP.has(node.tagName)) return;

    if (node.hasAttribute && node.hasAttribute('placeholder')) {
      const zh = mapText(node.getAttribute('placeholder'));
      if (zh) { node.setAttribute('placeholder', zh); hits++; }
    }
    for (const c of Array.from(node.childNodes)) walk(c);
  }

  walk(document.body);

  // 叶子节点上的按钮 / 链接 / 标签文案，文本节点没覆盖到的在这里补一刀。
  document.querySelectorAll('button, a, label, h1, h2, h3, span, div, p').forEach((el) => {
    if (el.children.length !== 0) return;
    const zh = mapText(el.textContent);
    if (zh && el.textContent.trim() !== zh) {
      el.textContent = zh;
      hits++;
    }
  });

  return JSON.stringify({ hits });
})()"""


def build_script(extra: dict[str, str] | None = None) -> str:
    """生成注入脚本；extra 可补充或覆盖词典。"""
    merged = dict(TRANSLATION_DICT)
    if extra:
        merged.update({k.lower(): v for k, v in extra.items()})
    return TRANSLATE_SCRIPT.replace("__DICT__", json.dumps(merged, ensure_ascii=False))


def apply_translation(bu: Any, extra: dict[str, str] | None = None) -> dict[str, Any]:
    """在当前页面注入汉化脚本，返回替换条数。"""
    raw = bu.js(build_script(extra))
    if isinstance(raw, dict):
        return raw
    if not raw:
        return {"hits": 0}
    try:
        return json.loads(raw)
    except (TypeError, ValueError):
        return {"raw": raw, "hits": 0}
