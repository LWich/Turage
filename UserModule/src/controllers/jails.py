from typing import ( List, Any )

from fastapi import ( APIRouter, Depends, HTTPException )

from sqlalchemy.ext.asyncio.session import AsyncSession
from redis import asyncio as aioredis

import storage.db as db
import storage.cache as cache
import utils.depends as depends

from schemas.jail import ( Jail, LoupeRequest, Loupe, Card )
from schemas.base import BaseResponse

from services.cards import get_random_card
from repositories.resources import ResourcesRepository
from repositories.jail import JailRepository
from repositories.jail_loupes import JailLoupesRepository
from repositories.cards_users import CardsUsersRepository
from repositories.cards_categories import CardsCategoriesRepository


router = APIRouter(
    prefix='/jails'
)


# TODO add cache
@router.get('/', response_model=List[Jail])
async def get_jails(session: AsyncSession=Depends(db.get_session)):
    """
    Return jails and their holders
    """
    jail_repo = JailRepository(session)
    jails = await jail_repo.select_jails()
    return [Jail(id=jail.id, 
                 name=jail.name,  
                 user_image=jail.user_image).model_dump() 
            for jail in jails]


# TODO add empty loupes
@router.get('/{id}/loupes', response_model=Loupe)
async def get_loupes(id: int,
                     payload: dict[str, Any]=Depends(depends.get_payload),
                     session: AsyncSession=Depends(db.get_session)):
    user_id = payload['user_id']
    repo = JailLoupesRepository(session)
    loupe = await repo.select_loupes(id, user_id)
    if loupe:
        return Loupe(
            hodki=loupe.hodki,
            amount_1=loupe.amount_1,
            amount_2=loupe.amount_2,
            amount_3=loupe.amount_3,
            amount_4=loupe.amount_4,
            amount_5=loupe.amount_5,
            amount_6=loupe.amount_6
        ).model_dump()
    return Loupe(
            hodki=0,
            amount_1=0,
            amount_2=0,
            amount_3=0,
            amount_4=0,
            amount_5=0,
            amount_6=0
        ).model_dump()


@router.post('/{id}', response_model=Card)
async def triger_loupe(id: int, 
                       request: LoupeRequest, 
                       payload: dict[str, Any]=Depends(depends.get_payload),
                       session: AsyncSession=Depends(db.get_session),
                       cache_session: aioredis.Redis=Depends(cache.get_session)):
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
    
    categories_ids = await cache_session.lrange('categories_ids', 0, -1)
    if not categories_ids:
        ids = await CardsCategoriesRepository(session).select_categories_ids(id)
        await cache_session.lpush('categories_ids', *ids)
        await cache_session.expire('categories_ids', 2*10**6)
        categories_ids = ids
    response = Card(id=-1, category_id=-1)
    res = get_random_card(categories_ids)
    cards_repo = CardsUsersRepository(session)
    if res:
        response.id = res[1]
        response.category_id = res[0]
        await cards_repo.add_card(res[0], res[1], user_id)
    await session.commit()

    return response.model_dump()


@router.post('/cards/take', response_model=BaseResponse)
async def take_all_rewards(payload: dict[str, Any]=Depends(depends.get_payload),
                           session: AsyncSession=Depends(db.get_session)):
    """
    Get rewards for all cards
    """
    user_id = payload['user_id']
    repo = CardsUsersRepository(session)
    await repo.get_all_rewards(user_id)
    await session.commit()
    return BaseResponse(message='OK').model_dump()


@router.post('/{id}/cards/{category_id}/take', response_model=BaseResponse)
async def take_card_rewards(id: int, 
                            category_id: int,
                            payload: dict[str, Any]=Depends(depends.get_payload),
                            session: AsyncSession=Depends(db.get_session)):
    """
    Get rewards for cards
    """
    user_id = payload['user_id']
    cards_users_repo = CardsUsersRepository(session)
    resources_repo = ResourcesRepository(session)
    if not await cards_users_repo.has_enough_cards(id, category_id, user_id):
        raise HTTPException(400, detail='not enough cards')
    rewards = await cards_users_repo.select_rewards(id, category_id)
    await resources_repo.update_recources(user_id, {
        'sugar': rewards.sugar,
        'cigarettes': rewards.cigarettes
    })
    await session.commit()
    return BaseResponse(message='OK').model_dump()
