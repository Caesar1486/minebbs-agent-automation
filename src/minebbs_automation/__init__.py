"""MineBBS Agent Automation 包。"""

from .client import FormSnapshot, MineBBSClient
from .config import AppConfig, load_config

__all__ = ["MineBBSClient", "FormSnapshot", "AppConfig", "load_config"]
__version__ = "1.0.0"
