import time


def wait_until(check, timeout=10, interval=1):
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
