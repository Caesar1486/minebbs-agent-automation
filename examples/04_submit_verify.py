"""04 提交编辑表单，跳回详情页后核对正文渲染。

提交后提示「内容正在审核中，当前仅自己可见」属于正常状态，不是失败。
"""

import time

import aha_browser_use as bu

from minebbs_automation import MineBBSClient

EDIT_URL = "https://<site>/resources/<slug.id>/edit"


def main() -> None:
    client = MineBBSClient(bu)
    client.open_page(EDIT_URL)
    print("submit:", client.submit())

    time.sleep(2.5)
    print("verify:", client.verify())


if __name__ == "__main__":
    main()
