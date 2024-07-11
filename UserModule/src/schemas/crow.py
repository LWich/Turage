from pydantic import BaseModel


class CrowResponse(BaseModel):
    reward: str
    value: int
    