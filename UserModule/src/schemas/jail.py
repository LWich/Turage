from pydantic import BaseModel


class Jail(BaseModel):
    id: int
    name: str
    image: str 
    user_image: str 

class LoupeRequest(BaseModel):
    loupe_id: int 
    