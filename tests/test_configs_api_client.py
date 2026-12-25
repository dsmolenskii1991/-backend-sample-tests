import logging

import allure
import pytest

from utils.config_loader import ConfigLoader

logger = logging.getLogger(__name__)


@pytest.fixture
def set_local_env(monkeypatch, empty_envs):
    logging.info("logging Setting local env")
    logger.info("logger Setting local env")
    monkeypatch.setenv("TEST_ENV", "local")


@pytest.fixture
def set_env_and_timeout(monkeypatch, empty_envs):
    monkeypatch.setenv("TEST_ENV", "local")
    monkeypatch.setenv("API_TIMEOUT", "7")


@pytest.fixture
def unknown_env(monkeypatch):
    monkeypatch.setenv("TEST_ENV", "unknown")


@pytest.fixture
def empty_envs(monkeypatch):
    for env in ("TEST_ENV", "API_TIMEOUT"):
        monkeypatch.delenv(env, raising=False)


@allure.feature("Configuration")
@allure.story("Default configuration")
@allure.title("Initialize API client with default configuration")
def test_empty_envs(empty_envs, api_client):
    with allure.step("Verify default API URL"):
        api_client = api_client
        assert api_client.base_url == "https://jsonplaceholder.typicode.com"
    with allure.step("Verify default timeout"):
        assert api_client.timeout == 5


@allure.feature("Configuration")
@allure.story("Environment overrides")
@allure.title("Use local timeout when no override is provided")
def test_local_env_timeout_missing(set_local_env, api_client):
    with allure.step("Verify local API URL"):
        api_client = api_client
        assert api_client.base_url == "http://localhost:8000"
    with allure.step("Verify local default timeout"):
        assert api_client.timeout == 2


@allure.feature("Configuration")
@allure.story("Environment overrides")
@allure.title("Override local API client timeout")
def test_local_env_plus_timeout(set_env_and_timeout, api_client):
    with allure.step("Verify local API URL"):
        api_client = api_client
        assert api_client.base_url == "http://localhost:8000"
    with allure.step("Verify integer timeout from environment"):
        assert isinstance(api_client.timeout, int)
        assert api_client.timeout == 7


@allure.feature("Configuration")
@allure.story("Invalid configuration")
@allure.title("Reject invalid configuration: {env_name}={env_value}")
@pytest.mark.parametrize(
    "env_name, env_value, expected_error",
    [("TEST_ENV", "unknown", KeyError), ("API_TIMEOUT", "abc", ValueError)],
    ids=["unknown env", "invalid timeout"],
)
def test_invalid_config(env_name, env_value, expected_error, monkeypatch):
    with allure.step("Set invalid environment value"):
        monkeypatch.setenv(env_name, env_value)
    with allure.step("Verify that loading raises the expected error"):
        with pytest.raises(expected_error):
            config = ConfigLoader("configs/config.json")
            config.load()
