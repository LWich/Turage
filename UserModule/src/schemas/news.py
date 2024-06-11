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


class NewsResponse(BaseModel):
    text: str 
    first_name: str 
    last_name: str 
    image: str 
