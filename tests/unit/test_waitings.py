from dataclasses import dataclass, field

import allure
import pytest

from utils import waitings

pytestmark = pytest.mark.unit


@dataclass
class FakeClock:
    elapsed: float = 0
    sleep_calls: list[float] = field(default_factory=list)

    def monotonic(self) -> float:
        return self.elapsed

    def sleep(self, duration: float) -> None:
        self.sleep_calls.append(duration)
        self.elapsed += duration


@pytest.fixture
def fake_clock(monkeypatch):
    clock = FakeClock()
    monkeypatch.setattr(waitings, "time", clock)
    return clock


@allure.feature("Polling")
@allure.story("Successful checks")
def test_immediate_success(fake_clock):
    calls = []

    def check():
        calls.append(fake_clock.elapsed)
        return True

    waitings.wait_until(check)
    assert calls == [0]
    assert fake_clock.sleep_calls == []


@allure.feature("Polling")
@allure.story("Successful checks")
def test_success_after_retries(fake_clock):
    results = iter([False, False, True])

    waitings.wait_until(lambda: next(results), timeout=5, interval=1)

    assert fake_clock.sleep_calls == [1, 1]
    assert fake_clock.elapsed == 2


@allure.feature("Polling")
@allure.story("Timeout")
def test_timeout_limits_sleep_and_check_count(fake_clock):
    calls = []

    def check():
        calls.append(fake_clock.elapsed)
        return False

    with pytest.raises(TimeoutError, match=r"timeout = 2\.5, attempted 3 times"):
        waitings.wait_until(check, timeout=2.5, interval=1)

    assert calls == [0, 1, 2]
    assert fake_clock.sleep_calls == [1, 1, 0.5]
    assert fake_clock.elapsed == 2.5


@allure.feature("Polling")
@allure.story("Timeout")
@pytest.mark.parametrize("check_duration", [1, 1.5], ids=["at-deadline", "after-deadline"])
def test_late_success_is_rejected(fake_clock, check_duration):
    def check():
        fake_clock.elapsed += check_duration
        return True

    with pytest.raises(TimeoutError, match="attempted 1 times"):
        waitings.wait_until(check, timeout=1)

    assert fake_clock.sleep_calls == []


@allure.feature("Polling")
@allure.story("Check errors")
def test_check_exception_is_propagated(fake_clock):
    error = RuntimeError("Check failed")

    def check():
        raise error

    with pytest.raises(RuntimeError) as caught:
        waitings.wait_until(check)

    assert caught.value is error
    assert fake_clock.sleep_calls == []


@allure.feature("Polling")
@allure.story("Argument validation")
@pytest.mark.parametrize(
    "timeout, interval, invalid_parameter",
    [(0, 1, "timeout"), (-1, 1, "timeout"), (1, 0, "interval"), (1, -1, "interval")],
)
def test_nonpositive_arguments_are_rejected(fake_clock, timeout, interval, invalid_parameter):
    def check():
        pytest.fail("Invalid arguments must be rejected before calling check")

    with pytest.raises(ValueError, match=f"{invalid_parameter} must be greater than zero"):
        waitings.wait_until(check, timeout=timeout, interval=interval)

    assert fake_clock.sleep_calls == []
