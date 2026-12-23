from hypothesis import given
from hypothesis import strategies as st

from utils.mask_headers import mask_headers

BASE_HEADERS = ["authorization", "cookie", "set-cookie", "x-api-key"]


def prepare_headers():
    return BASE_HEADERS + [header.upper() for header in BASE_HEADERS]


@given(
    headers=st.dictionaries(
        keys=st.one_of(st.sampled_from(prepare_headers()), st.text()), values=st.text()
    ),
)
def test_mask_headers(headers):
    result = mask_headers(headers)
    for key, value in result.items():
        if key.lower() in BASE_HEADERS:
            assert value == "***"
        else:
            assert value == headers[key]
    assert headers.keys() == result.keys()
    assert result is not headers
