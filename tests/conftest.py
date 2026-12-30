import pytest
import requests

from clients.api_client import ApiClient
from models.api_config import ApiConfig
from models.post import Post
from services.posts_service import PostsService
from utils.config_loader import ConfigLoader
from utils.configure_retries import configure_retries


@pytest.fixture()
def api_config() -> ApiConfig:
    return ConfigLoader().load()


@pytest.fixture(scope="session")
def http_session():
    with requests.Session() as session:
        configure_retries(session)
        yield session


@pytest.fixture()
def api_client(http_session, api_config: ApiConfig):
    return ApiClient(session=http_session, base_url=api_config.base_url, timeout=api_config.timeout)


@pytest.fixture(scope="function")
def posts_service(api_client):
    return PostsService(api_client=api_client)


@pytest.fixture()
def make_post():
    def build_post(*, title: str = "Test post", body: str = "Test body", user_id: int = 1) -> Post:
        return Post(user_id=user_id, title=title, body=body)

    return build_post


@pytest.fixture()
def post_factory(posts_service):
    """Demonstrate resource cleanup; JSONPlaceholder does not persist created posts."""
    posts_ids = []
    errors = []

    def create_post(title, body, user_id):
        post_body = {"title": title, "body": body, "userId": user_id}
        post = Post.from_dict(post_body)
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
