from requests.structures import CaseInsensitiveDict


def mask_headers(headers: dict | CaseInsensitiveDict):
    result = dict(headers)
    headers_to_mask = ("authorization", "cookie", "set-cookie", "x-api-key")
    for header in result:
        if header.lower() in headers_to_mask:
            result[header] = "***"
    return result


original_headers = {
    "authorization": "Bearer token",
    "Accept": "application/json",
    "X-API-KEY": "secret",
    "Content-Type": "application/json",
}
