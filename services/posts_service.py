from clients.api_client import ApiClient
from models.post import Post


class PostsService:
    def __init__(self, api_client: ApiClient, path: str = "/posts") -> None:
        self.api_client = api_client
        self.path = path

    def get_posts_by_user(self, user_id: int) -> list[Post]:
        response = self.api_client.get(
            path=self.path,
            params={"userId": user_id},
        )
        posts_raw = response.json()
        return [Post.from_dict(post) for post in posts_raw]

    def create_post(self, post: Post) -> Post:
        response = self.api_client.post(path=self.path, payload=post.to_dict())
        return Post.from_dict(response.json())

    def delete_post(self, post_id: int) -> None:
        self.api_client.delete(path=self.path + f"/{post_id}")
