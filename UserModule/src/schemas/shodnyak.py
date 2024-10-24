from pydantic import BaseModel


class TasksResponse(BaseModel):
    tasks: str

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "tasks": "[{'id': 1, 'award': 10, 'description': 'Description', 'cost': '{'soap': 10}', 'user_id': 10, 'done': True}]"
                }
            ]
        }
    }


class StatusResponse(BaseModel):
    start_date: str
    awards_gathering: bool
    take_shod_reward: bool

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "start_date": "2024-06-21 00:00:00",
                    "awards_gathering": False,
                    "take_shod_reward": False
                }
            ]
        }
    }


class RewardResponse(BaseModel):
    soap: int
    knife: int 
    makeshift: int 
    poison: int

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "soap": 0,
                    "knife": 200_000,
                    "poison": 200_000,
                    "makeshift": 200_000
                },
                {
                    "soap": 1000,
                    "knife": 1_000_000,
                    "poison": 1_000_000,
                    "makeshift": 1_000_000
                }
            ]
        }
    }