import logging
from collections.abc import Mapping
from typing import Any

import requests

from protocols.protocols import ResponseProtocol, SessionProtocol

logger = logging.getLogger(__name__)


class ApiClient:
    def __init__(self, session: SessionProtocol, base_url: str, timeout: int = 5) -> None:
        self.base_url = base_url
        self.session = session
        self.timeout = timeout

    def get(self, path: str, params: Mapping[str, Any] | None = None) -> ResponseProtocol:
        response = self._request(method="GET", path=path, params=params)
        return response

    def post(self, path: str, payload: Mapping[Any, Any] | None = None) -> ResponseProtocol:
        response = self._request(method="POST", path=path, payload=payload)
        return response

    def delete(self, path: str) -> ResponseProtocol:
        response = self._request(method="DELETE", path=path)
        return response

    def _request(
        self,
        method: str,
        path: str,
        *,
        params: Mapping[str, Any] | None = None,
        payload: Mapping[Any, Any] | None = None,
    ) -> ResponseProtocol:
        resulted_url = self.base_url + path
        methods = ("GET", "POST", "DELETE")
        if method not in methods:
            raise ValueError(f"Unexpected method, expected one of {methods}, got {method}")
        try:
            logger.info("Executing %s %s", method, resulted_url)
            match method:
                case "GET":
                    response = self.session.get(
                        resulted_url,
                        params=params,
                        timeout=self.timeout,
                    )
                case "POST":
                    response = self.session.post(resulted_url, json=payload, timeout=self.timeout)
                case "DELETE":
                    response = self.session.delete(resulted_url, timeout=self.timeout)
            logger.info("Received %s for %s %s", response.status_code, method, resulted_url)
            response.raise_for_status()
        except requests.RequestException:
            logger.exception("Expected success, but got exception")
            raise
        return response
