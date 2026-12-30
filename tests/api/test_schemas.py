import http

import allure
import pytest
from jsonschema import validate

from schemas.get_posts_schema import GET_POSTS_SCHEMA

pytestmark = pytest.mark.api


@allure.feature("Posts")
@allure.story("Response schema")
@allure.title("Validate posts response schema")
def test_get_posts_response_matches_schema(api_client):
    with allure.step("Get posts for user with ID 2"):
        raw_response = api_client.get(path="/posts", params={"userId": 2})
        response = raw_response.json()
    with allure.step("Verify successful response"):
        assert raw_response.status_code == http.HTTPStatus.OK
    with allure.step("Validate response against posts schema"):
        validate(instance=response, schema=GET_POSTS_SCHEMA)


@allure.feature("Posts")
@allure.story("Filtering posts")
@allure.title("Get posts by user ID with API client")
def test_get_posts_filters_by_user(api_client):
    with allure.step("Get posts for user with ID 2"):
        raw_response = api_client.get(path="/posts", params={"userId": 2})
        response = raw_response.json()
    with allure.step("Verify that posts exist"):
        assert len(response) > 0
    with allure.step("Verify that all posts belong to user 2"):
        incorrect_posts = [post for post in response if post.get("userId") != 2]
        assert len(incorrect_posts) == 0
