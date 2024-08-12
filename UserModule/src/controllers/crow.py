import json
from typing import Any
from random import choice
from datetime import datetime

from sqlalchemy.ext.asyncio.session import AsyncSession

from fastapi import ( APIRouter, Depends, HTTPException )

from repositories.users_and_items import UsersItemsRepository
from repositories.resources import ResourcesRepository
from repositories.user import UserRepository
from repositories.commons_user import CommonsUserRepository
from repositories.items import ItemsRepository

import utils.depends as depends
import storage.db as db
from services.crow import ( get_random_rewards, get_rewards_from_boxes )
from schemas.crow import CrowResponse
from schemas.base import StatusResponse


router = APIRouter(prefix='/crow')


@router.get('/', response_model=StatusResponse)
async def has_crow(payload: dict[str, Any]=Depends(depends.get_payload),
                   session: AsyncSession=Depends(db.get_session)):
    """
    Return status has crow or not

    status:
    1 - there's no crow
    2 - collected a crow
    3 - didn't collect the crow
    """
    user_id = payload['user_id']

    user_repo = UserRepository(session)
    users_and_items_repo = UsersItemsRepository(session)

    if not await users_and_items_repo.has_crow(user_id):
        return StatusResponse(status=1).model_dump()
    
    user = await user_repo.select_user_by_id(user_id)
    if (datetime.today() - user.take_crow).days >= 1:
        return StatusResponse(status=2).model_dump()

    return StatusResponse(status=3).model_dump()


@router.post('/', response_model=CrowResponse)
async def take_rewards(payload: dict[str, Any]=Depends(depends.get_payload),
                       session: AsyncSession=Depends(db.get_session)):
    """
    Get rewards by crow
    """
    user_id = payload['user_id']

    users_and_items_repo = UsersItemsRepository(session)
    user_repo = UserRepository(session)
    resource_repo = ResourcesRepository(session)
    commons_user_repo = CommonsUserRepository(session)

    if not await users_and_items_repo.has_crow(user_id):
        raise HTTPException(400, 'has not crow')
    
    [reward, value] = get_random_rewards()
    match reward:
        case'soap':
            await resource_repo.update_recources(user_id, {'soap': value})
        case 'damage':
            await user_repo.update_damage(user_id, value)
        case 'limit':
            await user_repo.plus_field(user_id, 'max_limit')
        case 'common':
            await commons_user_repo.add_days_to_common(user_id, 5)
    
    await user_repo.update(user_id, {'take_crow': datetime.today()})

    await session.commit()
    
    return CrowResponse(reward=reward, value=value).model_dump()


@router.post('/boxes/{id}', response_model=CrowResponse)
async def get_rewards_from_box(id: int, 
                               payload: dict[str, Any]=Depends(depends.get_payload),
                               session: AsyncSession=Depends(db.get_session)):
    """
    Выдаёт награды за открытие коробок

    Пример id: 1 - это коробка за 15 билетов, 
    2 - это коробка за 20 билетов и тд

    reward в теле запроса могу быть следующими: set, crow, damage, 
    soap, common, cigarettes, sugar, toilet_paper, condensed_milk
    """
    user_id = payload['user_id']

    if id not in (1, 2, 3):
        raise HTTPException(400, 'wrong id, it should be between 1 and 3')

    resources_repo = ResourcesRepository(session)
    user_items_repo = UsersItemsRepository(session)
    user_repo = UserRepository(session)
    items_repo = ItemsRepository(session)

    need_tickets = 10 + 5 * (id - 1)
    if not await resources_repo.has_enough_resources(user_id, {'tickets': need_tickets}):
        raise HTTPException(400, 'not enough tickets')
    await resources_repo.update_recources(user_id, {'tickets': -need_tickets})
    
    [reward, value] = get_rewards_from_boxes(id)
    match reward:
        case 'crow':
            await user_items_repo.get_crow(user_id)
        case 'damage':
            reward = choice(['knife', 'poison', 'makeshift'])
            await resources_repo.update_recources(user_id, {reward: value})
        case 'set':
            item_id = await items_repo.get_by_name('tattoo_baryga', 'id')
            await user_items_repo.add_item(user_id, item_id)
            item = await user_items_repo.get_item_by_id(user_id, item_id)
            value = item.amount
        case _:
            await resources_repo.update_recources(user_id, {reward: value})

    await session.commit()

    return CrowResponse(reward=reward, value=value).model_dump()
