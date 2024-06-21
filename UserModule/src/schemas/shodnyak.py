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

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "start_date": "2024-06-21 00:00:00",
                    "awards_gathering": False
                }
            ]
        }
    }