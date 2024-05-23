from pydantic import BaseModel


class BuyCommonResponse(BaseModel):
    soap: int 
    days: int


class TakeCommonResponse(BaseModel):
    days: int
