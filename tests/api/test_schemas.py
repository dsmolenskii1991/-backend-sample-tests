import http

import allure
from jsonschema import validate

from schemas.get_posts_schema import schema


@allure.feature("Posts")
@allure.story("Response schema")
@allure.title("Validate posts response schema")
def test_get_schema(api_client):
    with allure.step("Get posts for user with ID 2"):
        client = api_client
        raw_response = client.get(path="/posts", params={"userId": 2})
        response = raw_response.json()
    with allure.step("Verify successful response"):
        assert raw_response.status_code == http.HTTPStatus.OK
    with allure.step("Validate response against posts schema"):
        validate(instance=response, schema=schema)


@allure.feature("Posts")
@allure.story("Filtering posts")
@allure.title("Get posts by user ID with API client")
def test_get_posts(api_client):
    with allure.step("Get posts for user with ID 2"):
        client = api_client
        raw_response = client.get(path="/posts", params={"userId": 2})
        response = raw_response.json()
    with allure.step("Verify that posts exist"):
        assert len(response) > 0
    with allure.step("Verify that all posts belong to user 2"):
        incorrect_posts = [post for post in response if post.get("userId") != 2]
        assert len(incorrect_posts) == 0
