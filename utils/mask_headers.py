from collections.abc import Mapping


def mask_headers(headers: Mapping[str, str]) -> dict[str, str]:
    result = dict(headers)
    headers_to_mask = ("authorization", "cookie", "set-cookie", "x-api-key")
    for header in result:
        if header.lower() in headers_to_mask:
            result[header] = "***"
    return result
