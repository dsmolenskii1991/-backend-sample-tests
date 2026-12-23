import json
import os

DEFAULT_CONFIG_PATH = "configs/config.json"


class ConfigLoader:
    def __init__(self, configpath):
        self.configpath = configpath

    def load(self):
        with open(self.configpath, "r", encoding="utf-8") as config:
            config = json.load(config)

        env_name = os.getenv("TEST_ENV", "stage")
        if env_name not in config:
            raise KeyError(f"{env_name} is not present in config.json")

        raw_timeout = os.getenv("API_TIMEOUT", config[env_name]["timeout"])
        try:
            timeout = int(raw_timeout)
        except ValueError:
            raise
        config[env_name]["timeout"] = timeout
        return config[env_name]
