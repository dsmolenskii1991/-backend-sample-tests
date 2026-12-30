import requests
from requests.adapters import HTTPAdapter, Retry


def configure_retries(session: requests.Session) -> requests.Session:
    retry = Retry(
        total=2,
        status=2,
        connect=0,
        read=0,
        other=0,
        status_forcelist={502, 503, 504},
        allowed_methods={"GET"},
        backoff_factor=0,
        raise_on_status=False,
        respect_retry_after_header=False,
    )
    session.mount(prefix="http://", adapter=HTTPAdapter(max_retries=retry))
    session.mount(prefix="https://", adapter=HTTPAdapter(max_retries=retry))
    return session
