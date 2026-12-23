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


def test_env_default_values(clear_envs, create_default_config):
    actual_config = create_default_config.load()
    expected_config = {"base_url": "https://jsonplaceholder.typicode.com", "timeout": 5}
    assert actual_config == expected_config, "configs mismatch"


def test_config_override(set_envs, create_default_config):
    actual_config = create_default_config.load()
    expected_config = {"base_url": "https://api.com", "timeout": 35}
    assert actual_config == expected_config, "configs_mismatch"


def test_incorrect_timeout(set_incorrect_timeout_envs):
    config = ConfigLoader(DEFAULT_CONFIG_PATH)
    with pytest.raises(ValueError):
        config.load()
