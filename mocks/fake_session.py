import http
from functools import wraps

from mocks.fake_response import FakeResponse


class FakeSession:
    def __init__(self, error_to_raise=None, status_code=None):
        self.last_get_attempt = None
        self.last_post_attempt = None
        self.last_delete_attempt = None
        self.error_to_raise = error_to_raise
        self.last_response = None
        self.status_code = status_code

    def check_error_to_raise(self):
        if self.error_to_raise is not None:
            raise self.error_to_raise

    @staticmethod
    def check_errors(func):
        @wraps(func)
        def wrapper(self, *args, **kwargs):
            self.check_error_to_raise()
            return func(self, *args, **kwargs)

        return wrapper

    @check_errors
    def get(self, url, timeout=None, params=None):
        json_data = [{"id": 5, "userId": 2, "title": "Hello", "body": "World"}]
        status_code = self.status_code if self.status_code is not None else http.HTTPStatus.OK
        fake_response = FakeResponse(status_code=status_code, response_data=json_data)
        self.last_get_attempt = {"url": url, "params": params, "timeout": timeout}
        self.last_response = fake_response
        return fake_response

    @check_errors
    def post(self, url, timeout=None, json=None):
        json_data = {"id": 5, "userId": 2, "title": "Hello", "body": "World"}
        status_code = self.status_code if self.status_code is not None else http.HTTPStatus.CREATED
        fake_response = FakeResponse(status_code=status_code, response_data=json_data)
        self.last_post_attempt = {"url": url, "payload": json, "timeout": timeout}
        self.last_response = fake_response
        return fake_response

    @check_errors
    def delete(self, url, timeout=None):
        status_code = (
            self.status_code if self.status_code is not None else http.HTTPStatus.NO_CONTENT
        )
        fake_response = FakeResponse(status_code=status_code)
        self.last_delete_attempt = {"url": url, "timeout": timeout}
        self.last_response = fake_response
        return fake_response
