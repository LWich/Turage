from pydantic import BaseModel
from typing import Any


class BaseResponse(BaseModel):
    message: str
    

class StatusResponse(BaseModel):
    status: int
    