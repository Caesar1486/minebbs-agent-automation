"""03 把草稿写回编辑器，读回结构与两层一致性校验。

校验通过（same 为真、标题 / 副标题 / 价格未变）后，再走 04 提交。
"""

import aha_browser_use as bu

from minebbs_automation import MineBBSClient

EDIT_URL = "https://<site>/resources/<slug.id>/edit"
DRAFT_FILE = "draft.html"


def main() -> None:
    client = MineBBSClient(bu)
    draft = open(DRAFT_FILE, encoding="utf-8").read()
    print(client.inject_draft(EDIT_URL, draft))


if __name__ == "__main__":
    main()
