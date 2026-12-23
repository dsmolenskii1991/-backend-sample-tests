import http
import json

import requests

from models.post import Post

BASE_URL = "https://jsonplaceholder.typicode.com/posts"


def test_get_post_by_id():
    response = requests.get(url=BASE_URL + "/1", timeout=5)
    assert response.status_code == http.HTTPStatus.OK
    post_raw = response.json()
    assert isinstance(post_raw, dict)
    post = Post.from_json(post_raw)
    assert post.user_id == 1 and post.id == 1


def test_get_post_with_filter():
    response = requests.get(url=BASE_URL, params={"userId": 2}, timeout=5)
    assert response.status_code == http.HTTPStatus.OK

    posts_list_raw = response.json()
    assert isinstance(posts_list_raw, list)
    assert len(posts_list_raw) > 0
    posts_list = [Post.from_json(post) for post in posts_list_raw]
    assert all(post.user_id == 2 for post in posts_list)


def test_create_post():
    post_json = {"title": "test_title", "body": "test_body", "userId": 1}
    test_post = Post.from_json(post_json)
    response = requests.post(url=BASE_URL, json=test_post.to_dict(), timeout=5)
    assert response.status_code == http.HTTPStatus.CREATED
    assert response.request.headers.get("Content-Type") == "application/json"
    body = response.request.body
    assert isinstance(body, (str, bytes, bytearray))
    prepared_body = Post.from_json(json.loads(body))
    assert test_post == prepared_body
    created_post = Post.from_json(response.json())
    assert isinstance(created_post.id, int)
    # Для тестов ставим id = id из запроса
    test_post.set_id(created_post.id)
    assert isinstance(response.json(), dict)
    assert test_post == created_post
