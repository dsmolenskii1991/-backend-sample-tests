import json

import allure
import pytest

from models.api_config import ApiConfig
from utils.config_loader import ConfigLoader

pytestmark = pytest.mark.unit


@pytest.fixture(autouse=True)
def clear_envs(monkeypatch):
    for env in ("TEST_ENV", "API_TIMEOUT"):
        monkeypatch.delenv(env, raising=False)


@pytest.fixture()
def set_incorrect_timeout_envs(monkeypatch):
    monkeypatch.setenv("TEST_ENV", "stage")
    monkeypatch.setenv("API_TIMEOUT", "invalid")


@pytest.fixture()
def set_envs(monkeypatch):
    monkeypatch.setenv("TEST_ENV", "local")
    monkeypatch.setenv("API_TIMEOUT", "35")


@pytest.fixture()
def create_default_config(config_path):
    return ConfigLoader(config_path)


@pytest.fixture()
def invalid_timeout_config(request, config_path, monkeypatch):
    timeout, source = request.param
    if source == "env":
        monkeypatch.setenv("API_TIMEOUT", str(timeout))
    else:
        config = json.loads(config_path.read_text(encoding="utf-8"))
        config["stage"]["timeout"] = timeout
        config_path.write_text(json.dumps(config), encoding="utf-8")
    return ConfigLoader(config_path)


@allure.feature("Configuration")
@allure.story("Default configuration")
@allure.title("Load default configuration without environment overrides")
def test_env_default_values(clear_envs, create_default_config):
    with allure.step("Load configuration"):
        actual_config = create_default_config.load()
    with allure.step("Verify default URL and timeout"):
        expected_config = ApiConfig(base_url="https://jsonplaceholder.typicode.com", timeout=5)
        assert actual_config == expected_config, "configs mismatch"


@allure.feature("Configuration")
@allure.story("Environment overrides")
@allure.title("Override configuration using environment variables")
def test_config_override(set_envs, create_default_config):
    with allure.step("Load configuration with environment overrides"):
        actual_config = create_default_config.load()
    with allure.step("Verify local URL and overridden timeout"):
        expected_config = ApiConfig(base_url="http://localhost:8000", timeout=35)
        assert actual_config == expected_config, "configs_mismatch"


@allure.feature("Configuration")
@allure.story("Invalid configuration")
@allure.title("Reject non-numeric timeout")
def test_incorrect_timeout(set_incorrect_timeout_envs, config_path):
    with allure.step("Create configuration loader"):
        config = ConfigLoader(config_path)
    with allure.step("Verify that loading raises ValueError"):
        with pytest.raises(ValueError):
            config.load()


@allure.feature("Configuration")
@allure.story("Invalid configuration")
@allure.title("Reject non-positive timeout")
@pytest.mark.parametrize(
    "invalid_timeout_config",
    [(0, "file"), (-1, "file"), (0, "env"), (-1, "env")],
    indirect=True,
    ids=["zero-in-file", "negative-in-file", "zero-in-env", "negative-in-env"],
)
def test_nonpositive_timeout(invalid_timeout_config):
    with allure.step("Verify invalid timeout is rejected before creating a client"):
        with pytest.raises(ValueError, match="API timeout must be greater than zero"):
            invalid_timeout_config.load()


@allure.feature("Configuration")
@allure.story("Default configuration")
@allure.title("Load repository configuration from another working directory")
def test_default_config_is_independent_of_working_directory(monkeypatch, tmp_path):
    with allure.step("Load repository configuration"):
        expected = ConfigLoader().load()
    with allure.step("Change working directory and load with a new loader"):
        monkeypatch.chdir(tmp_path)
        actual = ConfigLoader().load()
    with allure.step("Verify the same configuration is loaded"):
        assert actual == expected
