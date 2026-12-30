import http
import json

import pytest
import requests

from clients.api_client import ApiClient
from mocks.fake_response import FakeResponse
from mocks.fake_session import FakeSession
from services.posts_service import PostsService

BASE_URL = "https://jsonplaceholder.typicode.com"


@pytest.fixture()
def config_path(tmp_path):
    path = tmp_path / "config.json"
    path.write_text(
        json.dumps(
            {
                "stage": {"base_url": BASE_URL, "timeout": 5},
                "local": {"base_url": "http://localhost:8000", "timeout": 2},
            }
        ),
        encoding="utf-8",
    )
    return path


@pytest.fixture(scope="function")
def fake_response(request):
    options = getattr(request, "param", {})
    return FakeResponse(**options)


@pytest.fixture(scope="function")
def fake_session(fake_response):
    return FakeSession(response=fake_response)


@pytest.fixture()
def fake_session_with_connection_error(fake_response):
    return FakeSession(
        response=fake_response, error_to_raise=requests.ConnectionError("Connection failed")
    )


@pytest.fixture(scope="function")
def api_client(fake_session):
    return ApiClient(fake_session, BASE_URL, timeout=7)


@pytest.fixture(scope="function")
def api_client_with_connection_error(fake_session_with_connection_error):
    return ApiClient(fake_session_with_connection_error, BASE_URL, timeout=7)


@pytest.fixture()
def fake_session_with_404():
    return FakeSession(response=FakeResponse(status_code=http.HTTPStatus.NOT_FOUND))


@pytest.fixture()
def api_client_with_404_errors(fake_session_with_404):
    return ApiClient(fake_session_with_404, BASE_URL)


@pytest.fixture(scope="function")
def posts_service(api_client):
    return PostsService(api_client)
