from collections.abc import Mapping
from copy import deepcopy
from typing import Any

import requests

from mocks.fake_response import FakeResponse


class FakeSession:
    def __init__(
        self,
        response: FakeResponse,
        error_to_raise: requests.RequestException | None = None,
    ) -> None:
        self.response = response
        self.error_to_raise = error_to_raise
        self.last_request: dict[str, Any] | None = None

    def request(
        self,
        method: str,
        url: str,
        *,
        timeout: int,
        params: Mapping[str, Any] | None = None,
        json: Mapping[Any, Any] | None = None,
    ) -> FakeResponse:
        self.last_request = {
            "method": method,
            "url": url,
            "timeout": timeout,
            "params": deepcopy(params),
            "json": deepcopy(json),
        }
        if self.error_to_raise is not None:
            raise self.error_to_raise
        return self.response
