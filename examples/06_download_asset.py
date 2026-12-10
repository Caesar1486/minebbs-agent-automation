"""06 下载资源安装包 / 站内附件，复用当前登录会话。

- 详情页下载入口通常为 /resources/<slug.id>/download。
- 附件直链在无会话时可能返回 403，属站点正常限制；带会话下载即可。
- 只在确认目标与范围后下载，不要把私有凭据写进本地路径。
"""

import aha_browser_use as bu

# 占位符：替换为真实资源下载入口
DOWNLOAD_URL = "https://<site>/resources/<slug.id>/download"


def main() -> dict:
    # 方式一：直接下载已知直链
    record = bu.download(DOWNLOAD_URL, filename="resource.zip", timeout=30)
    print("path:", record.get("path"), "bytes:", record.get("bytes"))
    return {"record": record}

    # 方式二：点击页面上的下载按钮触发浏览器下载
    # record = bu.click(download_button_ref)
    # record = bu.wait_for_download(timeout=30)


if __name__ == "__main__":
    main()
