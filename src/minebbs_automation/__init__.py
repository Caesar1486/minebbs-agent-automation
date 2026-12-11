"""MineBBS Agent Automation 包。"""

from .client import FormSnapshot, MineBBSClient
from .config import AppConfig, load_config
from .translate import TRANSLATION_DICT, apply_translation, build_script

__all__ = [
    "MineBBSClient",
    "FormSnapshot",
    "AppConfig",
    "load_config",
    "TRANSLATION_DICT",
    "apply_translation",
    "build_script",
]
__version__ = "1.0.0"
