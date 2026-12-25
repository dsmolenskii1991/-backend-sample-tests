import allure
import pytest

from utils.config_loader import DEFAULT_CONFIG_PATH, ConfigLoader


@pytest.fixture()
def clear_envs(monkeypatch):
    for env in ("TEST_ENV", "API_TIMEOUT"):
        monkeypatch.delenv(env, raising=False)


@pytest.fixture()
def set_incorrect_timeout_envs(monkeypatch):
    monkeypatch.setenv("TEST_ENV", "stage")
    monkeypatch.setenv("API_TIMEOUT", "invalid")


@pytest.fixture()
def set_envs(monkeypatch):
    monkeypatch.setenv("TEST_ENV", "prod")
    monkeypatch.setenv("API_TIMEOUT", "35")


@pytest.fixture()
def create_default_config():
    config = ConfigLoader(DEFAULT_CONFIG_PATH)
    return config


@allure.feature("Configuration")
@allure.story("Default configuration")
@allure.title("Load default configuration without environment overrides")
def test_env_default_values(clear_envs, create_default_config):
    with allure.step("Load configuration"):
        actual_config = create_default_config.load()
    with allure.step("Verify default URL and timeout"):
        expected_config = {"base_url": "https://jsonplaceholder.typicode.com", "timeout": 5}
        assert actual_config == expected_config, "configs mismatch"


@allure.feature("Configuration")
@allure.story("Environment overrides")
@allure.title("Override configuration using environment variables")
def test_config_override(set_envs, create_default_config):
    with allure.step("Load configuration with environment overrides"):
        actual_config = create_default_config.load()
    with allure.step("Verify production URL and overridden timeout"):
        expected_config = {"base_url": "https://api.com", "timeout": 35}
        assert actual_config == expected_config, "configs_mismatch"


@allure.feature("Configuration")
@allure.story("Invalid configuration")
@allure.title("Reject non-numeric timeout")
def test_incorrect_timeout(set_incorrect_timeout_envs):
    with allure.step("Create configuration loader"):
        config = ConfigLoader(DEFAULT_CONFIG_PATH)
    with allure.step("Verify that loading raises ValueError"):
        with pytest.raises(ValueError):
            config.load()
