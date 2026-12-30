from typing import Any, Mapping, Protocol


class ResponseProtocol(Protocol):
    status_code: int

    def json(self) -> Any:
        pass

    def raise_for_status(self) -> None:
        pass


class SessionProtocol(Protocol):
    def request(
        self,
        method: str,
        url: str,
        *,
        timeout: int,
        params: Mapping[str, Any] | None = None,
        json: Mapping[Any, Any] | None = None,
    ) -> ResponseProtocol:
        pass
