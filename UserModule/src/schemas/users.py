from typing import ( Optional, List )

from pydantic import BaseModel


class UserRequest(BaseModel):
    id: int 
    first_name: str 
    last_name: str 
    image: str


class RecourcesRequest(BaseModel):
    authority: int = 0
    rubles: int = 0
    sugar: int = 0
    poison: int = 0
    makeshift: int = 0
    cigarettes: int = 0
    knife: int = 0
    energy: int = 0
    condensed_milk: int = 0
    soap: int = 0
    toilet_paper: int = 0
    tickets: int = 0
    

class UpdateAccount(BaseModel):
    first_name: Optional[str] = ''
    last_name: Optional[str] = ''


class IventoryItem(BaseModel):
    id: int
    name: str 
    type: str 
    amount: int 
    active: bool


class UserInfoResponse(BaseModel):
    image: str
    first_name: str 
    last_name: str 
    inventory: List[IventoryItem]
    talant_points: int
    has_commons: List[bool]
    keys_status: int
