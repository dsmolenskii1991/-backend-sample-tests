import allure
import pytest

from models.post import Post

pytestmark = pytest.mark.unit


@allure.feature("Post model")
@allure.story("Deserialization")
@pytest.mark.parametrize("post_id", [None, 5])
def test_from_dict(post_id):
    data = {"userId": 2, "title": "Hello", "body": "World"}
    if post_id is not None:
        data["id"] = post_id

    post = Post.from_dict(data)

    assert post == Post(user_id=2, title="Hello", body="World", id=post_id)


@allure.feature("Post model")
@allure.story("Required fields")
@pytest.mark.parametrize("missing_field", ["userId", "title", "body"])
def test_from_dict_rejects_missing_required_field(missing_field):
    data = {"userId": 2, "title": "Hello", "body": "World"}
    del data[missing_field]

    with pytest.raises(KeyError) as error:
        Post.from_dict(data)

    assert error.value.args == (missing_field,)


@allure.feature("Post model")
@allure.story("Serialization")
@pytest.mark.parametrize("post_id", [None, 5])
def test_to_dict(post_id):
    post = Post(user_id=2, title="Hello", body="World", id=post_id)
    expected = {"userId": 2, "title": "Hello", "body": "World"}
    if post_id is not None:
        expected["id"] = post_id

    assert post.to_dict() == expected
