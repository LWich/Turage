from typing import List

from pydantic import BaseModel


class Jail(BaseModel):
    id: int
    name: str
    user_image: str 

class JailsResponse(BaseModel):
    jail_id: int
    type: int
    jails: List[Jail]

class LoupeRequest(BaseModel):
    loupe_id: int 

class Loupe(BaseModel):
    hodki: int
    amount_1: int
    amount_2: int
    amount_3: int
    amount_4: int
    amount_5: int
    amount_6: int

class Card(BaseModel): 
    id: int
    category_id: int 
    
class UserCards(BaseModel):
    jail_id: int
    jail_name: str
    category_id: int
    sugar: int 
    cigarettes: int 
    amount_1: int
    amount_2: int
    amount_3: int
    amount_4: int
    amount_5: int
    amount_6: int
    amount_7: int


class ZapretRequest(BaseModel):
    type: int 
