import http
from copy import deepcopy

import requests


class FakeResponse:
    def __init__(self, error_to_raise=None, status_code=http.HTTPStatus.OK, response_data=None):
        self.error_to_raise = error_to_raise
        self.status_code = status_code
        self.response_data = response_data

    def json(self):
        return deepcopy(self.response_data)

    def raise_for_status(self):
        if self.error_to_raise is not None:
            raise self.error_to_raise
        elif self.status_code in range(400, 600):
            raise requests.HTTPError(response=self)  # type: ignore[arg-type]
        else:
            return None
