from pydantic import BaseModel
from typing import Annotated


class CardsResponse(BaseModel):
    cards: str | None = None
    error: str | None = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "cards": "2C,AD",
                    "error": ""
                },
                {
                    "cards": "",
                    "error": "game wasn't started"
                }
            ]
        }
    }


class CardsAndChangesResponse(BaseModel):
    cards: str | None = None
    error: str | None = None
    changes: int | None = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "cards": "2C,AD",
                    "changes": 2,
                    "error": ""
                },
                {
                    "cards": "",
                    "changes": 0,
                    "error": "game wasn't started"
                }
            ]
        }
    }


class LevelResponse(BaseModel):
    level: int