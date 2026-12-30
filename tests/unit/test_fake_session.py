import allure
import pytest
import requests

from clients.api_client import ApiClient
from mocks.fake_response import FakeResponse
from mocks.fake_session import FakeSession

pytestmark = pytest.mark.unit


@allure.feature("Fake session")
@allure.story("Request recording")
@pytest.mark.parametrize("method", ["get", "post"])
def test_request_arguments_are_snapshots(fake_session, method):
    client = ApiClient(fake_session, base_url="https://example.test")
    data = {"tags": ["original"]}
    if method == "get":
        client.get("/posts", params=data)
        field = "params"
    else:
        client.post("/posts", payload=data)
        field = "json"

    data["tags"].append("changed")

    assert fake_session.last_request[field] == {"tags": ["original"]}


@allure.feature("Fake session")
@allure.story("Connection errors")
def test_failed_request_is_recorded():
    error = requests.ConnectionError("Connection failed")
    session = FakeSession(response=FakeResponse(), error_to_raise=error)
    client = ApiClient(session, base_url="https://example.test")

    with pytest.raises(requests.ConnectionError) as caught:
        client.delete("/posts/5")

    assert caught.value is error
    assert session.last_request == {
        "method": "DELETE",
        "url": "https://example.test/posts/5",
        "timeout": 5,
        "params": None,
        "json": None,
    }
