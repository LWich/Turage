from pydantic import BaseModel


class BrigadeRequest(BaseModel):
    name: str
    icon: str | None = ""
    arms: str | None = ""
    requirements: str | None = "{}"

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "name": "My Brigade",
                    "icon": "icon.png",
                    "arms": "arms.png",
                    "requirements": '{"authority": 1000000}'
                }
            ]
        }
    }


class LevelsResponse(BaseModel):
    talent_a: int
    talent_b: int
    talent_c: int

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "talent_a": 0,
                    "talent_b": 0,
                    "talent_c": 0
                }
            ]
        }
    }


class EditRequest(BaseModel):
    name: str = ""
    icon: str = ""
    arms: str = ""
    rank: str = ""

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "name": "My Brigade",
                    "icon": "",
                    "arms": "arms.png",
                    "rank": ''
                }
            ]
        }
    }