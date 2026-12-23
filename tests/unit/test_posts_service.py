from models.post import Post

BASE_URL = "https://jsonplaceholder.typicode.com"


def test_fake_posts_service_get(posts_service):
    posts = posts_service
    raw_result = [{"id": 5, "userId": 2, "title": "Hello", "body": "World"}]
    expected_posts = [Post.from_json(p) for p in raw_result]
    actual_posts = posts.get_posts_by_user(2)
    assert expected_posts == actual_posts


def test_fake_posts_service_create(posts_service):
    posts = posts_service
    post_json = {"userId": 2, "title": "Hello", "body": "World"}
    post = Post.from_json(post_json)
    response = posts.create_post(post)
    assert all(
        [
            response.id == 5,
            response.user_id == 2,
            response.title == "Hello",
            response.body == "World",
        ]
    )


def test_fake_posts_service_delete(posts_service):
    posts = posts_service
    response = posts.delete_post(4)
    assert response is None
