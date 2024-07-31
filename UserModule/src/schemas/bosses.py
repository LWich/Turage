from pydantic import BaseModel
from typing import Any 


class BossResponse(BaseModel):
    id: int 
    limit: int 
    max_limit: int
    background: str
    image: str
    image_2: str 
    image_3: str 
    image_4: str
    name: str
    poison: int
    makeshift: int
    knife: int
    cigarettes: int
    authority: int
    toilet_paper: int
    health: int
    sugar: int
    soap: int 
    rubles: int
    max_count: int | None
    count: int | None
    keys: int
    user_keys: int 
    victories: int 
    achievements_1: int 
    achievements_2: int 
    achievements_3: int 
    achievements_4: int 


class BossRewardsResponse(BaseModel):
    knife: int 
    makeshift: int
    poison: int
    cigarettes: int
    authority: int
    toilet_paper: int
    sugar: int
    max_count: int | None 
    rubles: int
    count: int | None
    soap: int

class BossSessionRequest(BaseModel):
    level: int
    type: str


class HasSessionResponse(BaseModel):
    status: int 
    boss_id: int
    level: int 
    type: str

    
class BuyTalantRequest(BaseModel):
    stage: int 
    talant_type: int


class SkillsRespose(BaseModel):
    skill_1: bool
    skill_2: bool
    skill_3: bool


class BuySkill(BaseModel):
    skill_id: int


class LastFightInfo(BaseModel):
    status: int 
    info: dict[str, Any]
