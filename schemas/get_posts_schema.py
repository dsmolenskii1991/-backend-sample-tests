GET_POSTS_SCHEMA = {
    "type": "array",
    "items": {
        "type": "object",
        "properties": {
            "id": {"type": "integer"},
            "userId": {"type": "integer"},
            "title": {"type": "string"},
            "body": {"type": "string"},
        },
        "additionalProperties": False,
        "required": ["id", "userId", "title", "body"],
    },
    "minItems": 1,
}
