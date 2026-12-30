import allure
import pytest

from models.post import Post

pytestmark = pytest.mark.unit


@allure.feature("Post fixtures")
@allure.story("Building posts")
@allure.title("Create independent posts with defaults and field overrides")
def test_make_post(make_post):
    default_post = make_post()
    custom_post = make_post(title="Custom title", body="Custom body", user_id=7)
    another_default_post = make_post()

    assert default_post == Post(user_id=1, title="Test post", body="Test body")
    assert custom_post == Post(user_id=7, title="Custom title", body="Custom body")
    assert another_default_post == default_post
    assert another_default_post is not default_post
