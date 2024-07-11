from pydantic import BaseModel


class KrishaResponse(BaseModel):
    already_taken: list[int]


class KrishaRequest(BaseModel):
    type: int
