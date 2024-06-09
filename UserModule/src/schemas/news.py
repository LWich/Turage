from pydantic import BaseModel


class NewsRequest(BaseModel):
    text: str
    date: str

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "text": "Player killed boss",
                    "date": "2024-05-22"
                }
            ]
        }
    }