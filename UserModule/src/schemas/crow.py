from pydantic import BaseModel


class CrowResponse(BaseModel):
    reward1: str 
    reward2: str | None = None
    value1: int
    value2: int | None = None
    