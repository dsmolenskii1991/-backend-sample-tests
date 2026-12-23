import http

import pytest
import requests

from clients.api_client import ApiClient
from mocks.fake_session import FakeSession
from services.posts_service import PostsService

BASE_URL = "https://jsonplaceholder.typicode.com"


@pytest.fixture(scope="function")
def fake_session():
    fake_session = FakeSession()
    return fake_session


@pytest.fixture()
def fake_session_with_connection_error():
    fake_session = FakeSession(error_to_raise=requests.ConnectionError)
    return fake_session


@pytest.fixture(scope="function")
def api_client(fake_session):
    api_client = ApiClient(fake_session, BASE_URL, timeout=7)
    return api_client


@pytest.fixture(scope="function")
def api_client_with_connection_error(fake_session_with_connection_error):
    api_client = ApiClient(fake_session_with_connection_error, BASE_URL, timeout=7)
    return api_client


@pytest.fixture()
def fake_session_with_404():
    fake_session = FakeSession(status_code=http.HTTPStatus.NOT_FOUND)
    return fake_session


@pytest.fixture()
def api_client_with_404_errors(fake_session_with_404):
    api_client = ApiClient(fake_session_with_404, BASE_URL)
    return api_client


@pytest.fixture(scope="function")
def posts_service(api_client):
    client = api_client
    posts_service = PostsService(client)
    return posts_service
