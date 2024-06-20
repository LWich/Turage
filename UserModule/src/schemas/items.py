from pydantic import BaseModel


class ItemResponse(BaseModel):
    items: str

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "items": """ [{"id": 1, "type": "pants", "name": "lala", "image": "", "cost": "", "damage": 10, "energy": 0, "time": 0}, ...] """
                }
            ]
        }
    }