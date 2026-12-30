import json
import os
from pathlib import Path

from models.api_config import ApiConfig

DEFAULT_CONFIG_PATH = Path(__file__).resolve().parents[1] / "configs" / "config.json"


class ConfigLoader:
    def __init__(self, configpath: str | Path = DEFAULT_CONFIG_PATH) -> None:
        self.configpath = configpath

    def load(self) -> ApiConfig:
        with open(self.configpath, "r", encoding="utf-8") as config_file:
            config = json.load(config_file)

        env_name = os.getenv("TEST_ENV", "stage")
        if env_name not in config:
            raise KeyError(f"{env_name} is not present in config.json")

        raw_timeout = os.getenv("API_TIMEOUT", config[env_name]["timeout"])
        timeout = int(raw_timeout)
        if timeout <= 0:
            raise ValueError("API timeout must be greater than zero")
        return ApiConfig(base_url=config[env_name]["base_url"], timeout=timeout)
