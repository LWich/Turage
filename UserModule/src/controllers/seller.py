from typing import Dict

from sqlalchemy.ext.asyncio.session import AsyncSession

from fastapi import ( APIRouter, Depends, HTTPException )

import utils.depends as depends
import storage.db as db
from schemas.base import BaseResponse

from repositories.resources import ResourcesRepository


router = APIRouter(prefix='/seller')


@router.post('/buy', response_model=BaseResponse)
async def buy_secret(payload: Dict = Depends(depends.get_payload),
                     session: AsyncSession = Depends(db.get_session)):
    """
    Buy secret if enough soap
    """
    user_id = payload['user_id']

    resources_repo = ResourcesRepository(session)

    if not await resources_repo.has_enough_resources(user_id, {'soap': 50}):
        raise HTTPException(400, 'user has not enough soap')
    await resources_repo.update_recources(user_id, {'soap': -50})

    # TODO GIVE RANDOM PRICE
    
    await session.commit()

    return BaseResponse(message='OK').model_dump()
