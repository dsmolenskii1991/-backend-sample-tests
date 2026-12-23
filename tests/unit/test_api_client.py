import http
import logging

import pytest
import requests

from mocks.fake_response import FakeResponse

BASE_URL = "https://jsonplaceholder.typicode.com"


def test_get_request_caplog(caplog, api_client):
    api_client = api_client
    expected_messages_in_log = [
        "Executing GET https://jsonplaceholder.typicode.com/posts",
        "Received 200 for GET https://jsonplaceholder.typicode.com/posts",
    ]
    with caplog.at_level(logging.INFO):
        api_client.get("/posts", params={"userId": 2})
    assert all(log in caplog.text for log in expected_messages_in_log)


def test_post_request_caplog(caplog, api_client):
    api_client = api_client
    expected_messages_in_log = [
        "Executing POST https://jsonplaceholder.typicode.com/posts",
        "Received 201 for POST https://jsonplaceholder.typicode.com/posts",
    ]
    with caplog.at_level(logging.INFO):
        api_client.post("/posts", payload={"userId": 2})
    assert all(log in caplog.text for log in expected_messages_in_log)


def test_get_request_error(caplog, api_client_with_connection_error):
    api_client = api_client_with_connection_error
    expected_message = "Expected success, but got exception"
    with caplog.at_level(logging.ERROR):
        with pytest.raises(requests.exceptions.ConnectionError):
            api_client.get("/posts", params={"userId": 2})
    connection_error_record = [
        record
        for record in caplog.records
        if record.levelno == logging.ERROR and record.getMessage() == expected_message
    ]
    assert len(connection_error_record) == 1
    assert connection_error_record[0].exc_info


def test_api_client_get(api_client):
    api_client = api_client
    response = api_client._request(method="GET", path="/posts", params={"userId": 2})
    assert isinstance(response, FakeResponse)
    assert api_client.session.last_response is response
    assert api_client.session.last_get_attempt == {
        "url": BASE_URL + "/posts",
        "params": {"userId": 2},
        "timeout": 7,
    }
    raw_response = api_client.get("/posts", params={"userId": 2})
    list_of_posts = raw_response.json()
    assert isinstance(list_of_posts, list) and all(isinstance(item, dict) for item in list_of_posts)
    assert list_of_posts == [{"id": 5, "userId": 2, "title": "Hello", "body": "World"}]


def test_api_client_post(api_client):
    api_client = api_client
    response = api_client.post("/posts", payload={"userId": 2})
    assert response.json() == {"id": 5, "userId": 2, "title": "Hello", "body": "World"}
    assert api_client.session.last_post_attempt == {
        "url": BASE_URL + "/posts",
        "payload": {"userId": 2},
        "timeout": 7,
    }


def test_invalid_method(api_client):
    api_client = api_client
    with pytest.raises(ValueError):
        api_client._request(method="INVALID", path="/posts")
    assert api_client.session.last_get_attempt is None
    assert api_client.session.last_post_attempt is None


def test_api_client_with_404_get(api_client_with_404_errors):
    api_client = api_client_with_404_errors
    with pytest.raises(requests.HTTPError) as error:
        api_client.get("/posts", params={"userId": 2})
    response = error.value.response
    assert response is not None
    assert response is api_client.session.last_response
    assert response.status_code is http.HTTPStatus.NOT_FOUND


def test_api_client_delete(api_client):
    api_client = api_client
    response = api_client.delete("/posts/4")
    assert response is api_client.session.last_response
    assert response.status_code is http.HTTPStatus.NO_CONTENT
    assert api_client.session.last_delete_attempt == {"url": BASE_URL + "/posts/4", "timeout": 7}


def test_api_client_with_404_delete(api_client_with_404_errors):
    api_client = api_client_with_404_errors
    with pytest.raises(requests.HTTPError) as error:
        api_client.delete("/posts/4")
    response = error.value.response
    assert response is not None
    assert response is api_client.session.last_response
    assert response.status_code is http.HTTPStatus.NOT_FOUND
