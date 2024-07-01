from pydantic import BaseModel
from typing import Annotated, List


class KatalaCardsResponse(BaseModel):
    cards: str | None = None
    error: str | None = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "cards": "2C,AD",
                    "error": ""
                }
            ]
        }
    }


class PokerCardsResponse(BaseModel):
    cards: str | None = None
    error: str | None = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "cards": "2C,AD,3H,4S,JD",
                    "error": ""
                }
            ]
        }
    }


class KatalaCardsAndChangesResponse(BaseModel):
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


class PokerCardsAndChangesResponse(BaseModel):
    cards: str | None = None
    error: str | None = None
    changes: int | None = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "cards": "2C,AD,3H,4S,JD",
                    "changes": 2,
                    "error": ""
                }
            ]
        }
    }


class LevelResponse(BaseModel):
    level: int


class AwardResponse(BaseModel):
    item_id: None | int = None
    resource: str | None = None
    error: str | None = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "item_id": 2,
                    "resource": """{"authority": 10000}""",
                    "error": ""
                }
            ]
        }
    }


class TattoosResponse(BaseModel):
    authority: int
    cigarettes: int
    sugar: int
    damage: int
    type_of_damage: str
    cards: List

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "authority": 6000,
                    "sugar": 11000,
                    "type_of_damage": "poison",
                    "damage": 6731,
                    "cards": [[1, 2], [23, 1]]
                }
            ]
        }
    }
