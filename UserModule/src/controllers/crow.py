from typing import Any

from sqlalchemy.ext.asyncio.session import AsyncSession

from fastapi import ( APIRouter, Depends, HTTPException )

from repositories.users_and_items import UsersItemsRepository
from repositories.resources import ResourcesRepository
from repositories.user import UserRepository
from repositories.commons_user import CommonsUserRepository

import utils.depends as depends
import storage.db as db
from services.crow import get_random_rewards
from schemas.base import BaseResponse


router = APIRouter(prefix='/crow')


@router.post('/', response_model=BaseResponse)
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
            bosses = await user_repo.select_bosses(user_id)
            bosses['max_limit_attacks'] += 1
            await user_repo.update_bosses(user_id, bosses)
        case 'common':
            await commons_user_repo.add_days_to_common(user_id, 5)
    
    await session.commit()
    
    return BaseResponse(message='OK').model_dump()


@router.post('/boxes/{id}')
async def get_rewards_from_box(id: int, 
                               payload: dict[str, Any]=Depends(depends.get_payload),
                               session: AsyncSession=Depends(db.get_session)):
    """
    Get rewards from box
    """
    if id not in (1, 2, 3):
        raise HTTPException(400, 'wrong id, it should be between 1 and 3')
    
    user_id = payload['user_id']

    await session.commit()