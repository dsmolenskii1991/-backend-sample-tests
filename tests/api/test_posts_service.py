from dataclasses import replace

import allure
import pytest

from models.post import Post

pytestmark = pytest.mark.api


@allure.feature("Posts")
@allure.story("Filtering posts")
@allure.title("Get posts by user ID through PostsService")
def test_real_get_posts(posts_service):
    with allure.step("Get posts for user with ID 2"):
        posts = posts_service.get_posts_by_user(2)
    with allure.step("Verify a non-empty list of Post objects"):
        assert isinstance(posts, list)
        assert len(posts) > 0
        assert all(isinstance(post, Post) for post in posts)
    with allure.step("Verify that all posts belong to user 2"):
        assert all(post.user_id == 2 for post in posts)


@allure.feature("Posts")
@allure.story("Creating posts")
@allure.title("Create post through PostsService")
def test_real_create_post(posts_service):
    with allure.step("Prepare post"):
        post_body = {"userId": 2, "title": "QA Test", "body": "Learning API Automation"}
        original_post = Post.from_dict(post_body)
    with allure.step("Create post"):
        actual_post = posts_service.create_post(original_post)
    with allure.step("Verify created post fields and assigned ID"):
        assert isinstance(actual_post, Post)
        expected_post = replace(original_post, id=actual_post.id)
        assert isinstance(actual_post.id, int)
        assert actual_post == expected_post
