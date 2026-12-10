"""02 打开编辑页，读回标题 / 副标题 / 价格 / 现有正文。

改写前先读回当前值，作为事实依据；只动正文，其余字段保持原样。
"""

import aha_browser_use as bu

from minebbs_automation import MineBBSClient

EDIT_URL = "https://<site>/resources/<slug.id>/edit"


def main() -> None:
    client = MineBBSClient(bu)
    snap = client.read_form(EDIT_URL)
    print({
        "title": snap.title,
        "tag": snap.tag,
        "price": snap.price,
        "html": snap.html,
    })


if __name__ == "__main__":
    main()
