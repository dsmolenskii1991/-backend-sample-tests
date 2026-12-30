import allure
import pytest
from hypothesis import given
from hypothesis import strategies as st
from requests.structures import CaseInsensitiveDict

from utils.mask_headers import mask_headers

pytestmark = pytest.mark.unit

BASE_HEADERS = ["authorization", "cookie", "set-cookie", "x-api-key"]


def prepare_headers():
    return BASE_HEADERS + [header.upper() for header in BASE_HEADERS]


@allure.feature("Header masking")
@allure.story("Sensitive header masking")
@allure.title("Mask sensitive headers and preserve other headers")
@given(
    headers=st.dictionaries(
        keys=st.one_of(st.sampled_from(prepare_headers()), st.text()), values=st.text()
    ),
)
def test_mask_headers(headers):
    original = headers.copy()
    with allure.step("Mask generated headers"):
        result = mask_headers(headers)
    with allure.step("Verify sensitive values are masked and other values preserved"):
        for key, value in result.items():
            if key.lower() in BASE_HEADERS:
                assert value == "***"
            else:
                assert value == headers[key]
    with allure.step("Verify header names are preserved"):
        assert headers.keys() == result.keys()
    with allure.step("Verify a new mapping is returned"):
        assert result is not headers
        assert headers == original


@allure.feature("Header masking")
@allure.story("Case-insensitive header names")
@pytest.mark.parametrize("mapping_type", [dict, CaseInsensitiveDict])
def test_mask_headers_preserves_original(mapping_type):
    headers = mapping_type(
        {
            "aUtHoRiZaTiOn": "Bearer example",
            "Accept": "application/json",
            "X-API-KEY": "example-key",
            "Content-Type": "application/json",
            "cOoKiE": "session=example",
            "sEt-CoOkIe": "session=example",
        }
    )
    original = dict(headers)

    result = mask_headers(headers)

    assert result == {
        "aUtHoRiZaTiOn": "***",
        "Accept": "application/json",
        "X-API-KEY": "***",
        "Content-Type": "application/json",
        "cOoKiE": "***",
        "sEt-CoOkIe": "***",
    }
    assert dict(headers) == original
