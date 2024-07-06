from pydantic import BaseModel


class CupResponse(BaseModel):
    resource: str


class CupsMenuResponse(BaseModel):
    common_days: int
    has_session: bool


class CupsResourcesResponse(BaseModel):
    common: int
    keys: int
    sugar: int 
    cigarettes: int 
    soap: int 
    poison: int 
    knife: int 
    makeshift: int
    toilet_paper: int
    condensed_milk: int


class CupsSessionResponse(BaseModel):
    user_image: str | None
    cup_1: str 
    cup_1_is_open: bool = False
    cup_2: str 
    cup_2_is_open: bool = False
    cup_3: str 
    cup_3_is_open: bool = False
    cup_4: str 
    cup_4_is_open: bool = False
    cup_5: str 
    cup_5_is_open: bool = False
    cup_6: str 
    cup_6_is_open: bool = False
    cup_7: str 
    cup_7_is_open: bool = False
    cup_8: str 
    cup_8_is_open: bool = False
    cup_9: str 
    cup_9_is_open: bool = False
    cup_10: str 
    cup_10_is_open: bool = False
    cup_11: str 
    cup_11_is_open: bool = False
    cup_12: str 
    cup_12_is_open: bool = False


class UserResponse(BaseModel):
    image: str 
    total_games: int 
    