import pytest
import requests

from clients.api_client import ApiClient
from models.post import Post
from services.posts_service import PostsService
from utils.config_loader import ConfigLoader

BASE_URL = "https://jsonplaceholder.typicode.com"


@pytest.fixture()
def api_config():
    config = ConfigLoader("configs/config.json")
    return config.load()


@pytest.fixture(scope="session")
def http_session():
    with requests.Session() as session:
        yield session


@pytest.fixture()
def api_client(http_session, api_config):
    api_client = ApiClient(
        session=http_session, base_url=api_config.get("base_url"), timeout=api_config.get("timeout")
    )
    return api_client


@pytest.fixture(scope="function")
def posts_service(api_client):
    posts_service = PostsService(api_client=api_client)
    return posts_service


@pytest.fixture()
def make_post(**overrides):
    expected_keys = ("title", "body", "user_id")
    for key in overrides.keys():
        if key not in expected_keys:
            raise ValueError(f"key = {key} is not in {expected_keys}")
    default_post = {"title": "Test post", "body": "Test body", "user_id": 1}
    default_post.update(overrides)
    default_post["userId"] = default_post.pop("user_id")

    post = Post.from_json(default_post)
    return post


@pytest.fixture()
def post_factory(posts_service):
    posts_ids = []
    errors = []

    def create_post(title, body, user_id):
        post_body = {"title": title, "body": body, "userId": user_id}
        post = Post.from_json(post_body)
        result = posts_service.create_post(post)
        posts_ids.append(result.id)
        return result

    yield create_post
    for post_id in posts_ids:
        try:
            posts_service.delete_post(post_id)
        except requests.exceptions.RequestException as error:
            errors.append(error)
    if errors:
        raise ExceptionGroup("Deletion failed with following errors", errors)
