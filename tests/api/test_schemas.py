import http

from jsonschema import validate

from schemas.get_posts_schema import schema


def test_get_schema(api_client):
    client = api_client
    raw_response = client.get(path="/posts", params={"userId": 2})
    response = raw_response.json()
    assert raw_response.status_code == http.HTTPStatus.OK
    validate(instance=response, schema=schema)


def test_get_posts(api_client):
    client = api_client
    raw_response = client.get(path="/posts", params={"userId": 2})
    response = raw_response.json()
    assert len(response) > 0
    incorrect_posts = [post for post in response if post.get("userId") != 2]
    assert len(incorrect_posts) == 0
