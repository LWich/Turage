from typing import ( List, Any )

from fastapi import ( APIRouter, Depends, HTTPException )

from sqlalchemy.ext.asyncio.session import AsyncSession

import storage.db as db
import utils.depends as depends
from schemas.jail import ( Jail, LoupeRequest )
from schemas.base import BaseResponse
from repositories.resources import ResourcesRepository
from repositories.jail import JailRepository
from repositories.jail_loupes import JailLoupesRepository


router = APIRouter(
    prefix='/jails'
)


@router.get('/', response_model=List[Jail])
async def get_jails(session: AsyncSession=Depends(db.get_session)):
    """
    Return jails and their holders
    """
    jail_repo = JailRepository(session)
    jails = await jail_repo.select_jails()
    return [Jail(id=jail.id, 
                 name=jail.name, 
                 image=jail.image, 
                 user_image=jail.user_image).model_dump() 
            for jail in jails]


@router.post('/{id}', response_model=BaseResponse)
async def triger_loupe(id: int, 
                       request: LoupeRequest, 
                       payload: dict[str, Any]=Depends(depends.get_payload),
                       session: AsyncSession=Depends(db.get_session)):
    """
    Create loupes for jail and update amount
    """
    user_id = payload['user_id']
    loupes_repo = JailLoupesRepository(session)
    await loupes_repo.insert_loupes(user_id, id)
    
    jail_repo = JailRepository(session)
    resources_repo = ResourcesRepository(session)
    energy = await jail_repo.select_energy(id)
    if not await resources_repo.has_enough_resources(user_id, {'energy': energy}):
        raise HTTPException(400, detail='not enough energy')
    
    await loupes_repo.increament_loupes(user_id, id, request.loupe_id)
    await resources_repo.update_recources(user_id, {'energy': -energy})
    
    await session.commit()

    return BaseResponse(message='OK').model_dump()
    