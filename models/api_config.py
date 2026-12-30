from dataclasses import dataclass


@dataclass(frozen=True)
class ApiConfig:
    base_url: str
    timeout: int
