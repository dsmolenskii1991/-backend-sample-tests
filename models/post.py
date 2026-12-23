from dataclasses import asdict, dataclass


@dataclass
class Post:
    user_id: int
    id: int | None
    title: str
    body: str

    @classmethod
    def from_json(cls, j):
        id = j.get("id")
        user_id = j.get("userId")
        title = j.get("title")
        body = j.get("body")
        return cls(user_id=user_id, id=id, title=title, body=body)

    def to_dict(self):
        aliases = {"user_id": "userId"}

        return {
            aliases.get(name, name): value
            for name, value in asdict(self).items()
            if value is not None
        }

    def set_id(self, id):
        self.id = id
