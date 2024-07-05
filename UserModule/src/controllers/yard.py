from datetime import datetime
from typing import ( Dict, Any )

from sqlalchemy.ext.asyncio.session import AsyncSession

from fastapi import ( APIRouter, Depends, HTTPException )

import controllers.seller as seller
import controllers.katala as katala
import controllers.poker as poker

from repositories.user import UserRepository

import utils.depends as depends
import storage.db as db
from schemas.base import ( StatusResponse, BaseResponse )


router = APIRouter(prefix="/yard")

router.include_router(seller.router)
router.include_router(katala.router)
router.include_router(poker.router)


@router.get('/', response_model=StatusResponse)
async def has_rewards(payload: Dict[str, Any] = Depends(depends.get_payload),
                      session: AsyncSession=Depends(db.get_session)):
    """
    Return user has rewards (result 1) or not (result 0)
    """
    user_id = payload['user_id']

    user_repo = UserRepository(session)
    user = await user_repo.select_user_by_id(user_id)

    if user.yard_rewards:
        delta = datetime.today() - user.yard_rewards
        if (delta.days * 1440 + delta.seconds // 60) >= 10:
            return StatusResponse(status=1).model_dump()
    else:
        return StatusResponse(status=1).model_dump()
    
    return StatusResponse(status=0).model_dump()


@router.post('/', response_model=BaseResponse)
async def start_timer(payload: Dict[str, Any] = Depends(depends.get_payload),
                      session: AsyncSession=Depends(db.get_session)):
    """
    Save new last take
    """
    user_id = payload['user_id']

    user_repo = UserRepository(session)
    user = await user_repo.select_user_by_id(user_id)

    if user.yard_rewards:
        delta = datetime.today() - user.yard_rewards
        if (delta.days * 1440 + delta.seconds // 60) < 10:
            raise HTTPException(400, 'can not take rewards')
    
    await user_repo.update_yard(user_id)

    await session.commit()

    return BaseResponse(message='OK').model_dump()