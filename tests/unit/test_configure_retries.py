from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread

import allure
import pytest
import requests
from requests.adapters import HTTPAdapter

from clients.api_client import ApiClient
from utils.configure_retries import configure_retries

pytestmark = pytest.mark.unit


@pytest.fixture
def retry_server(request):
    statuses = request.param
    methods: list[str] = []

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.respond()

        def do_POST(self):
            self.respond()

        def do_DELETE(self):
            self.respond()

        def respond(self):
            status = statuses[min(len(methods), len(statuses) - 1)]
            methods.append(self.command)
            self.rfile.read(int(self.headers.get("Content-Length", 0)))
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", "2")
            self.end_headers()
            self.wfile.write(b"{}")

        def log_message(self, format, *args):
            pass

    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}", methods
        finally:
            server.shutdown()
            thread.join(timeout=5)
            assert not thread.is_alive(), "Retry test server did not stop"


@pytest.fixture
def retry_client(retry_server, http_session, monkeypatch):
    # Keep loopback traffic independent of proxy settings in the developer's environment.
    monkeypatch.setattr(http_session, "trust_env", False)
    url, _ = retry_server
    return ApiClient(http_session, base_url=url, timeout=2)


@allure.feature("API client")
@allure.story("Retry configuration")
@allure.title("Configure GET retries for transient server errors")
@pytest.mark.parametrize("prefix", ["http://", "https://"])
def test_session_params(prefix):
    with requests.Session() as old_session:
        with allure.step("Configure retries for the session"):
            new_session = configure_retries(old_session)

        with allure.step("Verify the original session uses an HTTP adapter"):
            assert new_session is old_session

            adapter = new_session.get_adapter(prefix)
            assert isinstance(adapter, HTTPAdapter)

        with allure.step("Verify retry limits, statuses, methods and backoff settings"):
            retry = adapter.max_retries
            assert retry.total == 2
            assert retry.status == 2
            assert retry.connect == 0
            assert retry.read == 0
            assert retry.other == 0
            assert retry.status_forcelist == {502, 503, 504}
            assert retry.allowed_methods == {"GET"}
            assert retry.backoff_factor == 0
            assert retry.raise_on_status is False
            assert retry.respect_retry_after_header is False

        with allure.step("Verify retry eligibility for GET and POST responses"):
            assert retry.is_retry("GET", status_code=503)
            assert not retry.is_retry("GET", status_code=404)
            assert not retry.is_retry("POST", status_code=503)


@allure.feature("API client")
@allure.story("Retry behavior")
@pytest.mark.parametrize(
    "retry_server, method, expected_status, attempts",
    [
        ([200], "get", 200, 1),
        ([502, 200], "get", 200, 2),
        ([503, 200], "get", 200, 2),
        ([504, 200], "get", 200, 2),
        ([503, 503, 200], "get", 200, 3),
        ([503, 503, 503, 200], "get", 503, 3),
        ([404, 200], "get", 404, 1),
        ([500, 200], "get", 500, 1),
        ([503, 200], "post", 503, 1),
        ([503, 200], "delete", 503, 1),
    ],
    indirect=["retry_server"],
    ids=[
        "immediate-success",
        "retry-502",
        "retry-503",
        "retry-504",
        "success-on-last-attempt",
        "retry-limit",
        "no-retry-404",
        "no-retry-500",
        "no-retry-post",
        "no-retry-delete",
    ],
)
def test_retry_behavior(retry_client, retry_server, method, expected_status, attempts):
    with allure.step("Send request through the configured HTTP session"):
        send = getattr(retry_client, method)
        if expected_status >= 400:
            with pytest.raises(requests.HTTPError) as error:
                send("/posts")
            response = error.value.response
        else:
            response = send("/posts")

    with allure.step("Verify final status and number of actual HTTP requests"):
        assert response is not None
        assert response.status_code == expected_status
        _, methods = retry_server
        assert methods == [method.upper()] * attempts
