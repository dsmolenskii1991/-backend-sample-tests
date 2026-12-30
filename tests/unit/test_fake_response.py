import allure
import pytest
import requests

from mocks.fake_response import FakeResponse

pytestmark = pytest.mark.unit


@allure.feature("Fake response")
@allure.story("HTTP status handling")
@allure.title("Raise HTTPError for status {status_code}")
@pytest.mark.parametrize("status_code", [400, 404, 500, 503, 599])
def test_error_status(status_code):
    with allure.step("Create response with error status"):
        fake = FakeResponse(status_code=status_code)
    with allure.step("Verify that status validation raises HTTPError"):
        with pytest.raises(requests.HTTPError) as error:
            fake.raise_for_status()

    with allure.step("Verify exception retains the original response"):
        assert isinstance(error.value.response, FakeResponse)
        assert fake is error.value.response


@allure.feature("Fake response")
@allure.story("HTTP status handling")
@allure.title("Accept status {status_code} without HTTPError")
@pytest.mark.parametrize("status_code", [200, 201, 204, 301])
def test_success_status(status_code):
    with allure.step("Create response with non-error status"):
        fake = FakeResponse(status_code=status_code)
    with allure.step("Verify that status validation returns None"):
        assert fake.raise_for_status() is None


@allure.feature("Fake response")
@allure.story("Exception override")
@allure.title("Raise configured exception regardless of status")
def test_override_exception():
    with allure.step("Create successful response with ConnectionError override"):
        fake = FakeResponse(status_code=200, error_to_raise=requests.ConnectionError)
    with allure.step("Verify that status validation raises ConnectionError"):
        with pytest.raises(requests.ConnectionError):
            fake.raise_for_status()
