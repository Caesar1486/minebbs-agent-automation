"""01 打开资源详情页并读正文。

把 URL 换成你自己的资源页地址。
"""

import aha_browser_use as bu

from minebbs_automation import MineBBSClient

URL = "https://<site>/resources/<slug.id>/"


def main() -> None:
    client = MineBBSClient(bu)
    print(client.open_page(URL))


if __name__ == "__main__":
    main()
