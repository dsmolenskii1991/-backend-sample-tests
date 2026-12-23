import pytest
import requests

from mocks.fake_response import FakeResponse


@pytest.mark.parametrize("status_code", [400, 404, 500, 503, 599])
def test_error_status(status_code):
    fake = FakeResponse(status_code=status_code)
    with pytest.raises(requests.HTTPError) as error:
        fake.raise_for_status()

    assert isinstance(error.value.response, FakeResponse)
    assert fake is error.value.response


@pytest.mark.parametrize("status_code", [200, 201, 204, 301])
def test_success_status(status_code):
    fake = FakeResponse(status_code=status_code)
    assert fake.raise_for_status() is None


def test_override_exception():
    fake = FakeResponse(status_code=200, error_to_raise=requests.ConnectionError)
    with pytest.raises(requests.ConnectionError):
        fake.raise_for_status()
