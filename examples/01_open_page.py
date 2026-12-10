"""01 打开资源详情页并读取正文。

运行环境：Agent 浏览器单元格，bu 平面可用。
把 RESOURCE_URL 换成你自己的资源页地址；不要在代码里写账号或凭据。
"""

import aha_browser_use as bu

# 占位符：替换为真实资源详情页，例如 https://<site>/resources/<slug.id>/
RESOURCE_URL = "https://<site>/resources/<slug.id>/"


def main() -> None:
    bu.navigate(RESOURCE_URL)
    bu.wait_for_load(timeout=8)

    # 读整页纯文本，先确认页面内容可达、未被登录墙拦住
    text = bu.get_page_text(max_chars=1000)
    print(text)

    # 需要结构化正文时用 extract_content，按标题 / 段落 / 列表提取
    # article = bu.extract_content(max_chars=6000)
    # print(article)


if __name__ == "__main__":
    main()
