"""04 把整理好的 HTML 草稿写回编辑器两层，并读回校验。

校验项：
- 可见层与隐藏字段内容一致；
- 小节 / 列表 / 代码块数量符合预期；
- 标题、副标题、价格未被改动。

注意：bu.js 只支持同步结果，不要用 Promise.then 或异步 fetch。
"""

import json

import aha_browser_use as bu

# 占位符：替换为真实资源编辑页与本地草稿文件
EDIT_URL = "https://<site>/resources/<slug.id>/edit"
DRAFT_FILE = "draft.html"

INJECT_SCRIPT = """(() => {
  const el = document.querySelectorAll('.fr-element')[0];
  const ta = document.querySelector('textarea[name=description_html]');
  el.innerHTML = __HTML__;
  ta.value = __HTML__;
  el.dispatchEvent(new Event('input', { bubbles: true }));
  el.blur();
  return JSON.stringify({
    len: el.innerHTML.length,
    h3: el.querySelectorAll('h3').length,
    ul: el.querySelectorAll('ul').length,
    ol: el.querySelectorAll('ol').length,
    pre: el.querySelectorAll('pre').length,
    same: el.innerHTML === ta.value,
    title: document.querySelector('input[name=title]').value,
    tag: document.querySelector('input[name=tag_line]').value,
    price: (document.querySelector('input[name=mjrcp_price]') || {}).value
  });
})()"""


def main() -> dict:
    bu.navigate(EDIT_URL)
    bu.wait_for_load(timeout=8)

    draft_html = open(DRAFT_FILE, encoding="utf-8").read()

    result = bu.js(INJECT_SCRIPT.replace("__HTML__", json.dumps(draft_html)))
    print(result)  # 按运行环境解析为 dict / JSON 字符串
    return {"raw": result}


if __name__ == "__main__":
    main()
