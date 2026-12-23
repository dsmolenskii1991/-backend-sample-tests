import logging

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


def test_empty_envs(empty_envs, api_client):
    api_client = api_client
    assert api_client.base_url == "https://jsonplaceholder.typicode.com"
    assert api_client.timeout == 5


def test_local_env_timeout_missing(set_local_env, api_client):
    api_client = api_client
    assert api_client.base_url == "http://localhost:8000"
    assert api_client.timeout == 2


def test_local_env_plus_timeout(set_env_and_timeout, api_client):
    api_client = api_client
    assert api_client.base_url == "http://localhost:8000"
    assert isinstance(api_client.timeout, int)
    assert api_client.timeout == 7


@pytest.mark.parametrize(
    "env_name, env_value, expected_error",
    [("TEST_ENV", "unknown", KeyError), ("API_TIMEOUT", "abc", ValueError)],
    ids=["unknown env", "invalid timeout"],
)
def test_invalid_config(env_name, env_value, expected_error, monkeypatch):
    monkeypatch.setenv(env_name, env_value)
    with pytest.raises(expected_error):
        config = ConfigLoader("configs/config.json")
        config.load()
