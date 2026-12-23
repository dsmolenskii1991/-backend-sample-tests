import requests
from requests.adapters import HTTPAdapter, Retry


def configure_retries(session: requests.Session):
    retry = Retry(
        total=2,
        status_forcelist={502, 503, 504},
        allowed_methods={"GET"},
        backoff_factor=0,
        raise_on_status=False,
        respect_retry_after_header=False,
    )
    adapter = HTTPAdapter(max_retries=retry)
    session.mount(prefix="https://", adapter=adapter)
    return session
