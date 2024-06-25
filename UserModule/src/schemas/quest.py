from typing import List

from pydantic import BaseModel


class QuestResponse(BaseModel):
    name: str 
    type: int
    total: int 
    completed_days: List[int]
    already_tacked: List[int]
    amount: int


class QuestRewardsRequest(BaseModel):
    type: int 
