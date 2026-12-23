import requests
from requests.adapters import HTTPAdapter

from utils.configure_retries import configure_retries


def test_session_params():
    with requests.Session() as old_session:
        new_session = configure_retries(old_session)

        assert new_session is old_session

        adapter = new_session.get_adapter("https://")
        assert isinstance(adapter, HTTPAdapter)

        retry = adapter.max_retries
        assert retry.total == 2
        assert retry.status_forcelist == {502, 503, 504}
        assert retry.allowed_methods == {"GET"}
        assert retry.backoff_factor == 0
        assert retry.raise_on_status is False
        assert retry.respect_retry_after_header is False

        assert retry.is_retry("GET", status_code=503)
        assert not retry.is_retry("GET", status_code=404)
        assert not retry.is_retry("POST", status_code=503)
