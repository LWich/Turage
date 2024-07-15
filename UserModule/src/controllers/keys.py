from typing import (Dict, Any)
from datetime import (datetime, timedelta)

from sqlalchemy.ext.asyncio.session import AsyncSession

from fastapi import ( APIRouter, Depends, HTTPException )

import storage.db as db
import utils.depends as depends

from schemas.keys import KeysResponse
from schemas.base import BaseResponse

from repositories.resources import ResourcesRepository
from repositories.users_and_items import UsersItemsRepository


router = APIRouter(prefix='/keys')


@router.get('/', response_model=KeysResponse)
async def get_keys(payload: Dict[str, Any] = Depends(depends.get_payload),
                   session: AsyncSession=Depends(db.get_session)):
    """
    Return info it has keys or not

    0 - does not have keys
    1 - not active
    2 - active
    """
    user_id = payload['user_id']
    status = 0
    days = 0

    user_items_repo = UsersItemsRepository(session)
    
    keys = await user_items_repo.get_keys(user_id)

    if keys and keys.active and keys.expires:
        days = (keys.expires - datetime.now()).days
        status = 2
    elif keys and not keys.active:
        status = 1

    return KeysResponse(status=status, days=days).model_dump()


@router.post('/activate', response_model=BaseResponse)
async def activate_keys(payload: Dict[str, Any] = Depends(depends.get_payload),
                        session: AsyncSession=Depends(db.get_session)):
    """
    Activate keys
    """
    user_id = payload['user_id']

    resources_repo = ResourcesRepository(session)
    user_items_repo = UsersItemsRepository(session)

    keys = await user_items_repo.get_keys(user_id)

    if keys and keys.expires and keys.active:
        raise HTTPException(400, 'already active')
    
    await resources_repo.update_recources(user_id, {'soap': -400})
    await user_items_repo.delete_item(user_id, keys.item_id)
    expires = datetime.today() + timedelta(days=30)
    await user_items_repo.add_item(user_id,
                                   keys.item_id, 
                                   expires=expires,
                                   active=True)

    await session.commit()

    return BaseResponse(message='OK').model_dump()


# @router.post('/extend', response_model=BaseResponse)
# async def extend_keys(payload: Dict[str, Any] = Depends(depends.get_payload),
#                       session: AsyncSession=Depends(db.get_session)):
#     """
#     Extend keys if exists
#     """
#     user_id = payload['user_id']

#     resources_repo = ResourcesRepository(session)
#     user_items_repo = UsersItemsRepository(session)

#     if not await resources_repo.has_enough_resources(user_id, {'soap': 200}):
#         raise HTTPException(400, 'not enough soap')
    
#     keys = await user_items_repo.get_keys(user_id)

#     if not (keys and keys.active):
#         raise HTTPException(400, 'wrong keys')
    
#     await resources_repo.update_recources(user_id, {'soap': -200})
#     await user_items_repo.add_days_to_keys(user_id)

#     await session.commit()
    
#     return BaseResponse(message='OK').model_dump()
