from pydantic import BaseModel


class KeysResponse(BaseModel):
    days: int
    status: int