import http
import json
from dataclasses import replace

import allure
import pytest

from models.api_config import ApiConfig
from models.post import Post

pytestmark = pytest.mark.api


@allure.feature("Posts")
@allure.story("Getting posts")
@allure.title("Get post by ID")
def test_get_post_by_id(http_session, api_config: ApiConfig):
    with allure.step("Get post with ID 1"):
        response = http_session.get(
            url=api_config.base_url + "/posts/1", timeout=api_config.timeout
        )
    with allure.step("Verify successful response and JSON object"):
        assert response.status_code == http.HTTPStatus.OK
        post_raw = response.json()
        assert isinstance(post_raw, dict)
    with allure.step("Verify post and user IDs"):
        post = Post.from_dict(post_raw)
        assert post.user_id == 1
        assert post.id == 1


@allure.feature("Posts")
@allure.story("Filtering posts")
@allure.title("Get posts by user ID")
def test_get_post_with_filter(http_session, api_config: ApiConfig):
    with allure.step("Get posts for user with ID 2"):
        response = http_session.get(
            url=api_config.base_url + "/posts",
            params={"userId": 2},
            timeout=api_config.timeout,
        )
    with allure.step("Verify successful response and non-empty list"):
        assert response.status_code == http.HTTPStatus.OK

        posts_list_raw = response.json()
        assert isinstance(posts_list_raw, list)
        assert len(posts_list_raw) > 0
    with allure.step("Verify that all posts belong to user 2"):
        posts_list = [Post.from_dict(post) for post in posts_list_raw]
        assert all(post.user_id == 2 for post in posts_list)


@allure.feature("Posts")
@allure.story("Creating posts")
@allure.title("Create post through HTTP API")
def test_create_post(http_session, api_config: ApiConfig):
    with allure.step("Prepare post payload"):
        post_json = {"title": "test_title", "body": "test_body", "userId": 1}
        test_post = Post.from_dict(post_json)
    with allure.step("Create post"):
        response = http_session.post(
            url=api_config.base_url + "/posts",
            json=test_post.to_dict(),
            timeout=api_config.timeout,
        )
    with allure.step("Verify creation status"):
        assert response.status_code == http.HTTPStatus.CREATED
    with allure.step("Verify JSON request headers and serialized payload"):
        assert response.request.headers.get("Content-Type") == "application/json"
        body = response.request.body
        assert isinstance(body, (str, bytes, bytearray))
        prepared_body = Post.from_dict(json.loads(body))
        assert test_post == prepared_body
    with allure.step("Verify created post and assigned ID"):
        response_data = response.json()
        assert isinstance(response_data, dict)
        created_post = Post.from_dict(response_data)
        assert isinstance(created_post.id, int)
        expected_post = replace(test_post, id=created_post.id)
        assert expected_post == created_post
