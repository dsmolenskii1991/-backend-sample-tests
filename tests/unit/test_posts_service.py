import allure

from models.post import Post

BASE_URL = "https://jsonplaceholder.typicode.com"


@allure.feature("Posts")
@allure.story("Filtering posts")
@allure.title("Convert API response into Post objects")
def test_fake_posts_service_get(posts_service):
    with allure.step("Prepare expected posts"):
        posts = posts_service
        raw_result = [{"id": 5, "userId": 2, "title": "Hello", "body": "World"}]
        expected_posts = [Post.from_json(p) for p in raw_result]
    with allure.step("Get posts for user with ID 2"):
        actual_posts = posts.get_posts_by_user(2)
    with allure.step("Verify returned Post objects"):
        assert expected_posts == actual_posts


@allure.feature("Posts")
@allure.story("Creating posts")
@allure.title("Convert created post response into Post object")
def test_fake_posts_service_create(posts_service):
    with allure.step("Prepare post"):
        posts = posts_service
        post_json = {"userId": 2, "title": "Hello", "body": "World"}
        post = Post.from_json(post_json)
    with allure.step("Create post"):
        response = posts.create_post(post)
    with allure.step("Verify created post fields"):
        assert all(
            [
                response.id == 5,
                response.user_id == 2,
                response.title == "Hello",
                response.body == "World",
            ]
        )


@allure.feature("Posts")
@allure.story("Deleting posts")
@allure.title("Return None after deleting post")
def test_fake_posts_service_delete(posts_service):
    with allure.step("Delete post with ID 4"):
        posts = posts_service
        response = posts.delete_post(4)
    with allure.step("Verify deletion returns None"):
        assert response is None
