import allure
import requests
from requests.adapters import HTTPAdapter

from utils.configure_retries import configure_retries


@allure.feature("API client")
@allure.story("Retry configuration")
@allure.title("Configure GET retries for transient server errors")
def test_session_params():
    with requests.Session() as old_session:
        with allure.step("Configure retries for the session"):
            new_session = configure_retries(old_session)

        with allure.step("Verify the original session uses an HTTP adapter"):
            assert new_session is old_session

            adapter = new_session.get_adapter("https://")
            assert isinstance(adapter, HTTPAdapter)

        with allure.step("Verify retry limits, statuses, methods and backoff settings"):
            retry = adapter.max_retries
            assert retry.total == 2
            assert retry.status_forcelist == {502, 503, 504}
            assert retry.allowed_methods == {"GET"}
            assert retry.backoff_factor == 0
            assert retry.raise_on_status is False
            assert retry.respect_retry_after_header is False

        with allure.step("Verify retry eligibility for GET and POST responses"):
            assert retry.is_retry("GET", status_code=503)
            assert not retry.is_retry("GET", status_code=404)
            assert not retry.is_retry("POST", status_code=503)
