from typing import Any, Mapping, Protocol


class ResponseProtocol(Protocol):
    status_code: int

    def json(self) -> Any:
        pass

    def raise_for_status(self) -> None:
        pass


class SessionProtocol(Protocol):
    def get(
        self, url: str, *, timeout: int, params: Mapping[str, Any] | None = None
    ) -> ResponseProtocol:
        pass

    def post(
        self, url: str, *, timeout: int, json: Mapping[Any, Any] | None = None
    ) -> ResponseProtocol:
        pass

    def delete(self, url: str, *, timeout: int) -> ResponseProtocol:
        pass
