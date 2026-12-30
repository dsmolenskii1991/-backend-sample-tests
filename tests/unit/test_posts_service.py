import allure
import pytest
import requests

from models.post import Post
from services.posts_service import PostsService

pytestmark = pytest.mark.unit

BASE_URL = "https://jsonplaceholder.typicode.com"


@allure.feature("Posts")
@allure.story("Filtering posts")
@allure.title("Convert API response into Post objects")
@pytest.mark.parametrize(
    "fake_response, expected_posts",
    [
        ({"response_data": []}, []),
        (
            {"response_data": [{"id": 5, "userId": 2, "title": "Hello", "body": "World"}]},
            [Post(id=5, user_id=2, title="Hello", body="World")],
        ),
        (
            {
                "response_data": [
                    {"id": 5, "userId": 2, "title": "Hello", "body": "World"},
                    {"id": 9, "userId": 2, "title": "Another", "body": "Post"},
                ]
            },
            [
                Post(id=5, user_id=2, title="Hello", body="World"),
                Post(id=9, user_id=2, title="Another", body="Post"),
            ],
        ),
    ],
    indirect=["fake_response"],
    ids=["empty", "single", "multiple"],
)
def test_fake_posts_service_get(posts_service, fake_session, expected_posts):
    with allure.step("Get posts for user with ID 2"):
        actual_posts = posts_service.get_posts_by_user(2)
    with allure.step("Verify returned Post objects"):
        assert expected_posts == actual_posts
    with allure.step("Verify request path and user filter"):
        assert fake_session.last_request == {
            "method": "GET",
            "json": None,
            "url": BASE_URL + "/posts",
            "params": {"userId": 2},
            "timeout": 7,
        }


@allure.feature("Posts")
@allure.story("Creating posts")
@allure.title("Convert created post response into Post object")
@pytest.mark.parametrize(
    "fake_response",
    [
        {
            "status_code": 201,
            "response_data": {"id": 5, "userId": 2, "title": "Hello", "body": "World"},
        }
    ],
    indirect=True,
)
@pytest.mark.parametrize("user_id", [2, 17])
def test_fake_posts_service_create(posts_service, fake_session, user_id, make_post):
    with allure.step("Prepare post"):
        post = make_post(user_id=user_id, title="Request title", body="Request body")
    with allure.step("Create post"):
        response = posts_service.create_post(post)
    with allure.step("Verify created post fields"):
        assert response == Post(id=5, user_id=2, title="Hello", body="World")
        assert post.id is None
    with allure.step("Verify request path and serialized payload"):
        assert fake_session.last_request == {
            "method": "POST",
            "params": None,
            "url": BASE_URL + "/posts",
            "json": {"userId": user_id, "title": "Request title", "body": "Request body"},
            "timeout": 7,
        }


@allure.feature("Posts")
@allure.story("Deleting posts")
@allure.title("Delete post {post_id} and return None")
@pytest.mark.parametrize("fake_response", [{"status_code": 204}], indirect=True)
@pytest.mark.parametrize("post_id", [4, 19])
def test_fake_posts_service_delete(posts_service, fake_session, post_id):
    with allure.step(f"Delete post with ID {post_id}"):
        response = posts_service.delete_post(post_id)
    with allure.step("Verify deletion returns None"):
        assert response is None
    with allure.step("Verify DELETE was sent for the requested post"):
        assert fake_session.last_request == {
            "method": "DELETE",
            "params": None,
            "json": None,
            "url": BASE_URL + f"/posts/{post_id}",
            "timeout": 7,
        }


@allure.feature("Posts")
@allure.story("Request errors")
@allure.title("Propagate {expected_error.__name__} from {operation}")
@pytest.mark.parametrize("operation", ["get", "create", "delete"])
@pytest.mark.parametrize(
    "client_fixture, expected_error",
    [
        ("api_client_with_connection_error", requests.ConnectionError),
        ("api_client_with_404_errors", requests.HTTPError),
    ],
    ids=["connection-error", "http-error"],
)
def test_posts_service_propagates_errors(request, client_fixture, expected_error, operation):
    client = request.getfixturevalue(client_fixture)
    service = PostsService(client)
    with allure.step("Verify the request error reaches the caller"):
        with pytest.raises(expected_error) as error:
            match operation:
                case "get":
                    service.get_posts_by_user(2)
                case "create":
                    service.create_post(Post(user_id=2, title="Hello", body="World"))
                case "delete":
                    service.delete_post(4)
    if expected_error is requests.HTTPError:
        with allure.step("Verify the exception retains the original response"):
            assert error.value.response is client.session.response
