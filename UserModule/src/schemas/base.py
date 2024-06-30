from pydantic import BaseModel


class BaseResponse(BaseModel):
    message: str
    

class StatusResponse(BaseModel):
    status: bool
    