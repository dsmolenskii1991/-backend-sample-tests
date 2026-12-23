from copy import deepcopy

from models.post import Post


def test_real_get_posts(posts_service):
    posts = posts_service.get_posts_by_user(2)
    assert isinstance(posts, list)
    assert len(posts) > 0
    assert all(isinstance(post, Post) for post in posts)
    assert all(post.user_id == 2 for post in posts)


def test_real_create_post(posts_service):
    post_body = {"userId": 2, "title": "QA Test", "body": "Learning API Automation"}
    original_post = Post.from_json(post_body)
    actual_post = posts_service.create_post(original_post)
    assert isinstance(actual_post, Post)
    expected_post = deepcopy(original_post)
    expected_post.id = actual_post.id
    assert isinstance(actual_post.id, int)
    assert actual_post == expected_post
