from models.post import Post


class PostsService:
    def __init__(self, api_client, path="/posts"):
        self.api_client = api_client
        self.path = path

    def get_posts_by_user(self, user_id):
        response = self.api_client.get(
            path=self.path,
            params={"userId": user_id},
        )
        posts_raw = response.json()
        posts = [Post.from_json(post) for post in posts_raw]
        return posts

    def create_post(self, post: Post):
        response = self.api_client.post(path=self.path, payload=post.to_dict())
        new_post = Post.from_json(response.json())
        return new_post

    def delete_post(self, post_id):
        self.api_client.delete(path=self.path + f"/{post_id}")
