"""06 把当前页面常见英文界面文案汉化显示。

只读展示辅助：不读写表单值，不碰密码框，不参与登录授权。
接入第三方浏览器服务、看不懂英文界面时先用这个把按钮 / 标签翻成中文。
"""

import aha_browser_use as bu

from minebbs_automation import apply_translation

# 可选：补充本页特有的英文文案，key 为英文原文，value 为中文。
EXTRA = {
    # "Start free": "免费开始",
}


def main() -> None:
    report = apply_translation(bu, extra=EXTRA)
    print(report)


if __name__ == "__main__":
    main()
