import http
import json

import allure
import requests

from models.post import Post

BASE_URL = "https://jsonplaceholder.typicode.com/posts"


@allure.feature("Posts")
@allure.story("Getting posts")
@allure.title("Get post by ID")
def test_get_post_by_id():
    with allure.step("Get post with ID 1"):
        response = requests.get(url=BASE_URL + "/1", timeout=5)
    with allure.step("Verify successful response and JSON object"):
        assert response.status_code == http.HTTPStatus.OK
        post_raw = response.json()
        assert isinstance(post_raw, dict)
    with allure.step("Verify post and user IDs"):
        post = Post.from_json(post_raw)
        assert post.user_id == 1 and post.id == 1


@allure.feature("Posts")
@allure.story("Filtering posts")
@allure.title("Get posts by user ID")
def test_get_post_with_filter():
    with allure.step("Get posts for user with ID 2"):
        response = requests.get(url=BASE_URL, params={"userId": 2}, timeout=5)
    with allure.step("Verify successful response and non-empty list"):
        assert response.status_code == http.HTTPStatus.OK

        posts_list_raw = response.json()
        assert isinstance(posts_list_raw, list)
        assert len(posts_list_raw) > 0
    with allure.step("Verify that all posts belong to user 2"):
        posts_list = [Post.from_json(post) for post in posts_list_raw]
        assert all(post.user_id == 2 for post in posts_list)


@allure.feature("Posts")
@allure.story("Creating posts")
@allure.title("Create post through HTTP API")
def test_create_post():
    with allure.step("Prepare post payload"):
        post_json = {"title": "test_title", "body": "test_body", "userId": 1}
        test_post = Post.from_json(post_json)
    with allure.step("Create post"):
        response = requests.post(url=BASE_URL, json=test_post.to_dict(), timeout=5)
    with allure.step("Verify creation status"):
        assert response.status_code == http.HTTPStatus.CREATED
    with allure.step("Verify JSON request headers and serialized payload"):
        assert response.request.headers.get("Content-Type") == "application/json"
        body = response.request.body
        assert isinstance(body, (str, bytes, bytearray))
        prepared_body = Post.from_json(json.loads(body))
        assert test_post == prepared_body
    with allure.step("Verify created post and assigned ID"):
        created_post = Post.from_json(response.json())
        assert isinstance(created_post.id, int)
        # Для тестов ставим id = id из запроса
        test_post.set_id(created_post.id)
        assert isinstance(response.json(), dict)
        assert test_post == created_post
