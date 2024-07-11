from pydantic import BaseModel


class SellerResponse(BaseModel):
    reward1: str 
    reward2: str | None = None
    value1: int
    value2: int | None = None
    count_of_set: int
    