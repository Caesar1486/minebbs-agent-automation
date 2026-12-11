"""配置加载。

读取项目根目录的 ``config.toml``，集中维护站点前缀、资源标识、草稿路径、
下载文件名与页面超时。CLI 不传对应参数时，用这里派生的地址；命令行参数可以覆盖。

``config.toml`` 是本地文件，已在 ``.gitignore`` 中忽略；``config.example.toml``
是入库的模板。
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class AppConfig:
    """解析后的运行配置。"""

    site_base: str = ""
    resource_slug: str = ""
    draft_file: str = "draft.html"
    download_filename: str = "resource.zip"
    wait_timeout: int = 8

    @property
    def detail_url(self) -> str:
        return f"{self.site_base}/resources/{self.resource_slug}/"

    @property
    def edit_url(self) -> str:
        return f"{self.site_base}/resources/{self.resource_slug}/edit"

    @property
    def download_url(self) -> str:
        return f"{self.site_base}/resources/{self.resource_slug}/download"

    def missing(self) -> list[str]:
        """返回尚未填写的关键配置项；空列表表示配置完整。"""
        missing: list[str] = []
        if not self.site_base:
            missing.append("site_base")
        if not self.resource_slug:
            missing.append("resource_slug")
        return missing


def _parse_simple_toml(text: str) -> dict[str, str]:
    """3.10 没有 tomllib 时的兜底解析，只支持本配置用到的 ``key = "value"`` 字符串。"""
    result: dict[str, str] = {}
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        result[key.strip()] = value.strip().strip('"').strip("'")
    return result


def _load_raw(path: Path) -> dict[str, object]:
    if not path.exists():
        return {}
    text = path.read_text(encoding="utf-8")
    try:
        import tomllib  # type: ignore[attr-defined]
    except ModuleNotFoundError:
        return _parse_simple_toml(text)  # type: ignore[return-value]
    return tomllib.loads(text)


def load_config(path: str | Path | None = None) -> AppConfig:
    """加载配置。未指定路径时读当前目录下的 ``config.toml``；文件缺失则用默认值。"""
    config_path = Path(path) if path else Path("config.toml")
    data = _load_raw(config_path)

    def _str(key: str, default: str) -> str:
        value = data.get(key, default)
        return str(value) if value is not None else default

    def _int(key: str, default: int) -> int:
        value = data.get(key, default)
        try:
            return int(value)  # type: ignore[arg-type]
        except (TypeError, ValueError):
            return default

    return AppConfig(
        site_base=_str("site_base", "").rstrip("/"),
        resource_slug=_str("resource_slug", ""),
        draft_file=_str("draft_file", "draft.html"),
        download_filename=_str("download_filename", "resource.zip"),
        wait_timeout=_int("wait_timeout", 8),
    )
