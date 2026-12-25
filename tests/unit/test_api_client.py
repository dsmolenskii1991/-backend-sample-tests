import http
import logging

import allure
import pytest
import requests

from mocks.fake_response import FakeResponse

BASE_URL = "https://jsonplaceholder.typicode.com"


@allure.feature("API client")
@allure.story("Request logging")
@allure.title("Log GET request and response")
def test_get_request_caplog(caplog, api_client):
    with allure.step("Prepare expected GET log messages"):
        api_client = api_client
        expected_messages_in_log = [
            "Executing GET https://jsonplaceholder.typicode.com/posts",
            "Received 200 for GET https://jsonplaceholder.typicode.com/posts",
        ]
    with allure.step("Execute GET request with INFO logging"):
        with caplog.at_level(logging.INFO):
            api_client.get("/posts", params={"userId": 2})
    with allure.step("Verify request and response log messages"):
        assert all(log in caplog.text for log in expected_messages_in_log)


@allure.feature("API client")
@allure.story("Request logging")
@allure.title("Log POST request and response")
def test_post_request_caplog(caplog, api_client):
    with allure.step("Prepare expected POST log messages"):
        api_client = api_client
        expected_messages_in_log = [
            "Executing POST https://jsonplaceholder.typicode.com/posts",
            "Received 201 for POST https://jsonplaceholder.typicode.com/posts",
        ]
    with allure.step("Execute POST request with INFO logging"):
        with caplog.at_level(logging.INFO):
            api_client.post("/posts", payload={"userId": 2})
    with allure.step("Verify request and response log messages"):
        assert all(log in caplog.text for log in expected_messages_in_log)


@allure.feature("API client")
@allure.story("Request logging")
@allure.title("Log connection error with exception details")
def test_get_request_error(caplog, api_client_with_connection_error):
    with allure.step("Prepare expected error message"):
        api_client = api_client_with_connection_error
        expected_message = "Expected success, but got exception"
    with allure.step("Verify that GET raises ConnectionError"):
        with caplog.at_level(logging.ERROR):
            with pytest.raises(requests.exceptions.ConnectionError):
                api_client.get("/posts", params={"userId": 2})
    with allure.step("Verify a single error log with exception details"):
        connection_error_record = [
            record
            for record in caplog.records
            if record.levelno == logging.ERROR and record.getMessage() == expected_message
        ]
        assert len(connection_error_record) == 1
        assert connection_error_record[0].exc_info


@allure.feature("API client")
@allure.story("GET requests")
@allure.title("Pass GET parameters and return session response")
def test_api_client_get(api_client):
    with allure.step("Execute internal GET request"):
        api_client = api_client
        response = api_client._request(method="GET", path="/posts", params={"userId": 2})
    with allure.step("Verify response identity and request arguments"):
        assert isinstance(response, FakeResponse)
        assert api_client.session.last_response is response
        assert api_client.session.last_get_attempt == {
            "url": BASE_URL + "/posts",
            "params": {"userId": 2},
            "timeout": 7,
        }
    with allure.step("Execute public GET request"):
        raw_response = api_client.get("/posts", params={"userId": 2})
        list_of_posts = raw_response.json()
    with allure.step("Verify decoded posts"):
        assert isinstance(list_of_posts, list) and all(
            isinstance(item, dict) for item in list_of_posts
        )
        assert list_of_posts == [{"id": 5, "userId": 2, "title": "Hello", "body": "World"}]


@allure.feature("API client")
@allure.story("POST requests")
@allure.title("Pass POST payload and return response")
def test_api_client_post(api_client):
    with allure.step("Execute POST request"):
        api_client = api_client
        response = api_client.post("/posts", payload={"userId": 2})
    with allure.step("Verify response body"):
        assert response.json() == {"id": 5, "userId": 2, "title": "Hello", "body": "World"}
    with allure.step("Verify URL, payload and timeout"):
        assert api_client.session.last_post_attempt == {
            "url": BASE_URL + "/posts",
            "payload": {"userId": 2},
            "timeout": 7,
        }


@allure.feature("API client")
@allure.story("Request validation")
@allure.title("Reject unsupported HTTP method before sending request")
def test_invalid_method(api_client):
    with allure.step("Verify that unsupported method raises ValueError"):
        api_client = api_client
        with pytest.raises(ValueError):
            api_client._request(method="INVALID", path="/posts")
    with allure.step("Verify that no GET or POST request was sent"):
        assert api_client.session.last_get_attempt is None
        assert api_client.session.last_post_attempt is None


@allure.feature("API client")
@allure.story("HTTP errors")
@allure.title("Raise HTTPError for GET response with status 404")
def test_api_client_with_404_get(api_client_with_404_errors):
    with allure.step("Verify that GET raises HTTPError"):
        api_client = api_client_with_404_errors
        with pytest.raises(requests.HTTPError) as error:
            api_client.get("/posts", params={"userId": 2})
    with allure.step("Verify exception retains the original 404 response"):
        response = error.value.response
        assert response is not None
        assert response is api_client.session.last_response
        assert response.status_code is http.HTTPStatus.NOT_FOUND


@allure.feature("API client")
@allure.story("DELETE requests")
@allure.title("Pass DELETE parameters and return response")
def test_api_client_delete(api_client):
    with allure.step("Delete post with ID 4"):
        api_client = api_client
        response = api_client.delete("/posts/4")
    with allure.step("Verify original response and status 204"):
        assert response is api_client.session.last_response
        assert response.status_code is http.HTTPStatus.NO_CONTENT
    with allure.step("Verify DELETE URL and timeout"):
        assert api_client.session.last_delete_attempt == {
            "url": BASE_URL + "/posts/4",
            "timeout": 7,
        }


@allure.feature("API client")
@allure.story("HTTP errors")
@allure.title("Raise HTTPError for DELETE response with status 404")
def test_api_client_with_404_delete(api_client_with_404_errors):
    with allure.step("Verify that DELETE raises HTTPError"):
        api_client = api_client_with_404_errors
        with pytest.raises(requests.HTTPError) as error:
            api_client.delete("/posts/4")
    with allure.step("Verify exception retains the original 404 response"):
        response = error.value.response
        assert response is not None
        assert response is api_client.session.last_response
        assert response.status_code is http.HTTPStatus.NOT_FOUND
