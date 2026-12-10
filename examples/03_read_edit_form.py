"""03 打开资源编辑页，读回现有标题 / 副标题 / 价格 / 正文。

用途：改写前先把当前内容读回来，作为事实依据；
只动正文，标题、副标题、价格、标签保持原样。
"""

import aha_browser_use as bu

# 占位符：替换为真实资源编辑页，例如 https://<site>/resources/<slug.id>/edit
EDIT_URL = "https://<site>/resources/<slug.id>/edit"

READ_SCRIPT = """(() => ({
  title: (document.querySelector('input[name=title]') || {}).value || '',
  tag:   (document.querySelector('input[name=tag_line]') || {}).value || '',
  price: (document.querySelector('input[name=mjrcp_price]') || {}).value || '',
  html:  (document.querySelector('textarea[name=description_html]') || {}).value || ''
}))()"""


def main() -> dict:
    bu.navigate(EDIT_URL)
    bu.wait_for_load(timeout=8)

    form = bu.js(READ_SCRIPT)
    # form 是返回的 JSON 字符串，按运行环境解析；这里只做只读展示
    print("title:", form)
    return {"raw": form}


if __name__ == "__main__":
    main()
