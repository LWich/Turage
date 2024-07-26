from typing import ( List, Any )

from fastapi import ( APIRouter, Depends, HTTPException )

from sqlalchemy.ext.asyncio.session import AsyncSession
from redis import asyncio as aioredis

import storage.db as db
import storage.cache as cache
import utils.depends as depends

from schemas.jail import ( JailsResponse, Jail, LoupeRequest, Loupe, Card, ZapretRequest )
from schemas.base import BaseResponse

from config import get_zapret_jail_id
from services.cards import get_random_card
from repositories.resources import ResourcesRepository
from repositories.jail import JailRepository
from repositories.jail_loupes import JailLoupesRepository
from repositories.cards_users import CardsUsersRepository
from repositories.cards_categories import CardsCategoriesRepository
from repositories.user import UserRepository


router = APIRouter(
    prefix='/jails'
)


@router.get('/', response_model=JailsResponse)
async def get_jails(payload: dict[str, Any]=Depends(depends.get_payload),
                    session: AsyncSession=Depends(db.get_session)):
    """
    Return jails and their holders
    """
    user_id = payload['user_id']

    jail_repo = JailRepository(session)
    user_repo = UserRepository(session)

    type = 0
    zapret = await user_repo.get_zapret(user_id)
    zapret_type = zapret.zapret_type
    if zapret_type != 0:
        type = 1
    elif zapret_type == 0 and await user_repo.has_zapret(user_id):
        type = 2
    
    jails = await jail_repo.select_jails()
    return JailsResponse(
        type=type,
        jail_id=get_zapret_jail_id(),
        jails=[Jail(id=jail.id, 
                 name=jail.name,  
                 user_image=jail.user_image).model_dump() 
            for jail in jails]).model_dump()


@router.get('/zapret')
async def get_zapret_type(payload: dict[str, Any]=Depends(depends.get_payload),
                          session: AsyncSession=Depends(db.get_session)):
    """
    Response: {'type': zapret_type}
    """
    user_id = payload['user_id']

    repo = UserRepository(session)

    zapret = await repo.get_zapret(user_id)

    return {'type': zapret.zapret_type}


@router.post('/zapret', response_model=BaseResponse)
async def choose_zapret_type(request: ZapretRequest,
                             payload: dict[str, Any]=Depends(depends.get_payload),
                             session: AsyncSession=Depends(db.get_session)):
    """
    Set zapret if has zapret
    """
    if request.type not in (1, 2, 3):
        raise HTTPException(400, 'wrong zapret type')

    user_id = payload['user_id']

    repo = UserRepository(session)

    if not await repo.has_zapret(user_id):
        raise HTTPException(400, 'user has not zapret')
    
    zapret = await repo.get_zapret(user_id)
    zapret_type = zapret.zapret_type
    if zapret_type != 0:
        raise HTTPException(400, 'already taken')

    await repo.set_zapret_type(user_id, request.type)

    await session.commit()

    return BaseResponse(message='OK').model_dump()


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

    amount = await loupes_repo.select_loupe(user_id, id, request.loupe_id)
    if amount == 20:
        raise HTTPException(400, detail='max loupes')
    
    jail_repo = JailRepository(session)
    resources_repo = ResourcesRepository(session)
    user_repo = UserRepository(session)

    energy = await jail_repo.select_energy(id)
    if not await resources_repo.has_enough_resources(user_id, {'energy': energy}):
        raise HTTPException(400, detail='not enough energy')
    
    past_hodki = await loupes_repo.select_hodki(user_id, id)
    new_hodki = await loupes_repo.increament_loupes(user_id, id, request.loupe_id)
    await resources_repo.update_recources(user_id, {'energy': -energy})
    await user_repo.update_energy(user_id, energy)

    if new_hodki > past_hodki and id == get_zapret_jail_id():
        user_repo = UserRepository(session)
        await user_repo.update_zapret(user_id, has_zapret=True)

    categories_ids = await CardsCategoriesRepository(session).select_categories_ids(id)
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
    resources_repo = ResourcesRepository(session)
    repo = CardsUsersRepository(session)
    values = await repo.get_min_values(user_id)
    for obj in values:
        await repo.update_amount(obj.id, obj.min_value)
        await resources_repo.update_recources(user_id, {'sugar': obj.sugar * obj.min_value, 'cigarettes': obj.cigarettes * obj.min_value})
    await session.commit()
    return BaseResponse(message='OK').model_dump()


@router.post('/cards/{category_id}/take', response_model=BaseResponse)
async def take_card_rewards(category_id: int,
                            payload: dict[str, Any]=Depends(depends.get_payload),
                            session: AsyncSession=Depends(db.get_session)):
    """
    Get rewards for cards
    """
    user_id = payload['user_id']
    cards_users_repo = CardsUsersRepository(session)
    resources_repo = ResourcesRepository(session)
    if not await cards_users_repo.has_enough_cards(category_id, user_id):
        raise HTTPException(400, detail='not enough cards')
    rewards = await cards_users_repo.select_rewards(category_id)
    await resources_repo.update_recources(user_id, {
        'sugar': rewards.sugar,
        'cigarettes': rewards.cigarettes
    })
    await cards_users_repo.update_cards(user_id, category_id)
    await session.commit()
    return BaseResponse(message='OK').model_dump()
