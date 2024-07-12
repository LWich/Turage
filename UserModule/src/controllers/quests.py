import json
from typing import Dict
from datetime import datetime

from sqlalchemy.ext.asyncio.session import AsyncSession

from fastapi import ( APIRouter, Depends, HTTPException )

import storage.db as db
import utils.depends as depends
from schemas.quest import ( QuestResponse, QuestRewardsRequest, ReplenishmentRequest )
from schemas.base import BaseResponse
from repositories.quest import QuestRepository
from repositories.resources import ResourcesRepository
from repositories.user import UserRepository


router = APIRouter(prefix='/quests')


REWARDS = {
    1: {'total': 3, 'resource': {'knife': 5000}},
    2: {'total': 7, 'resource': {'poison': 20000}},
    3: {'total': 14, 'resource': {'tickets': 200}},
    4: {'total': 21, 'resource': {'chips': 10}},
    5: {'total': 30, 'resource': {'energy': 5000}}
}


@router.get('/', response_model=QuestResponse)
async def get_current_quest(session: AsyncSession = Depends(db.get_session),
                            payload: Dict = Depends(depends.get_payload)):
    """
    Endpoint returns current quest text
    """
    user_id = payload['user_id']

    user_repo = UserRepository(session)
    quest_repo = QuestRepository(session)

    cur_quest = await quest_repo.current_quest()
    if not cur_quest:
        raise HTTPException(400, 'does not have any quest')
    
    quest = await user_repo.select_quest(user_id)

    return QuestResponse(name=cur_quest.name,
                         amount=quest['amount'],
                         need_amount=cur_quest.amount,
                         type=cur_quest.type,
                         total=quest['total'],
                         already_taked=quest['already_taked'],
                         completed_days=quest['completed_days']).model_dump()


@router.post('/', response_model=BaseResponse)
async def get_rewards(request: QuestRewardsRequest,
                      session: AsyncSession = Depends(db.get_session),
                      payload: Dict = Depends(depends.get_payload)):
    """
    Get rewards for quests
    """
    user_id = payload['user_id']
    if request.type not in REWARDS.keys():
        raise HTTPException(400, 'wrong type')
    resources_repo = ResourcesRepository(session)
    user_repo = UserRepository(session)

    quest = await user_repo.select_quest(user_id)

    if request.type in quest['already_taked']:
        raise HTTPException(400, 'already taken')

    rewards = REWARDS.get(request.type)
    if rewards['total'] > quest['total']:
        raise HTTPException(400, 'not enough quests')
    
    quest['already_taked'].append(request.type)
    await user_repo.update(user_id, {'quest': json.dumps(quest)})

    await resources_repo.update_recources(user_id, rewards['resource'])

    await session.commit()

    return BaseResponse(message='OK').model_dump()


@router.post('/replenishment_day', response_model=BaseResponse)
async def replenishment_day(request: ReplenishmentRequest, 
                            session: AsyncSession = Depends(db.get_session),
                            payload: Dict = Depends(depends.get_payload)):
    """
    replenishment day if enough resources
    """
    if not (1 <= request.day <= 31) or datetime.today().day < request.day:
        raise HTTPException(400, 'wrong day')

    user_id = payload['user_id']
    
    resources_repo = ResourcesRepository(session)
    user_repo = UserRepository(session)

    if not await resources_repo.has_enough_resources(user_id, {'soap': 20}):
        raise HTTPException(400, 'not enough soap')
    
    await resources_repo.update_recources(user_id, {'soap': -20})

    quest = await user_repo.select_quest(user_id)
    quest['completed_days'].append(request.day)
    quest['total'] += 1
    await user_repo.update(user_id, {'quest': json.dumps(quest)})

    await session.commit()

    return BaseResponse(message='OK').model_dump()
