from pydantic import BaseModel


class Jail(BaseModel):
    id: int
    name: str
    image: str 
    user_image: str 

class LoupeRequest(BaseModel):
    loupe_id: int 
    
class Card(BaseModel):
    jail_id: int
    jail_name: str
    jail_image: str 
    category_id: int
    sugar: int 
    cigarettes: int 
    amount_1: int
    card_1_image: str
    amount_2: int
    card_2_image: str
    amount_3: int
    card_3_image: str
    amount_4: int
    card_4_image: str
    amount_5: int
    card_5_image: str
    amount_6: int
    card_6_image: str
    amount_7: int
    card_7_image: str


class CardChance(BaseModel):
    id: int 
    category_id: int 
    chance: float 
