import allure
from hypothesis import given
from hypothesis import strategies as st

from utils.mask_headers import mask_headers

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
