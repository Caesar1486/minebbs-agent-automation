"""05 复用当前会话下载资源安装包或附件。

附件直链在无会话时可能返回 403，属站点正常限制。
"""

import aha_browser_use as bu

from minebbs_automation import MineBBSClient

DOWNLOAD_URL = "https://<site>/resources/<slug.id>/download"


def main() -> None:
    client = MineBBSClient(bu)
    print(client.download(DOWNLOAD_URL, "resource.zip"))


if __name__ == "__main__":
    main()
