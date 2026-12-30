import time
from collections.abc import Callable


def wait_until(check: Callable[[], bool], timeout: float = 10, interval: float = 1) -> None:
    """Poll until success before the deadline; the callback itself is not interrupted."""
    if timeout <= 0:
        raise ValueError("timeout must be greater than zero")
    if interval <= 0:
        raise ValueError("interval must be greater than zero")
    deadline = time.monotonic() + timeout
    attempts = 0
    while time.monotonic() < deadline:
        attempts += 1
        result = check()
        remaining_time = deadline - time.monotonic()
        if result and remaining_time > 0:
            return None
        elif remaining_time <= 0:
            break
        else:
            time_to_sleep = min(remaining_time, interval)
            time.sleep(time_to_sleep)

    raise TimeoutError(f"operation exceeded timeout = {timeout}, attempted {attempts} times")
