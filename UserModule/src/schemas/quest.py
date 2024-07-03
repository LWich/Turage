from typing import List

from pydantic import BaseModel


class QuestResponse(BaseModel):
    name: str 
    type: int
    total: int 
    need_amount: int
    completed_days: List[int]
    already_taked: List[int]
    amount: int


class QuestRewardsRequest(BaseModel):
    type: int 


class ReplenishmentRequest(BaseModel):
    day: int