import aiohttp
from typing import ( Any, List )

from sqlalchemy.ext.asyncio.session import AsyncSession

from fastapi import ( APIRouter, Depends, Request, HTTPException )

import lib.vk as vk
import utils.depends as depends
import storage.db as db
import repositories.user as user_repository
import repositories.resources as resources_repository
import utils.hash
import utils.exceptions as exceptions
import schemas.users as users_schemas
import schemas.base as base
from repositories.cards import CardsRepository
from schemas.jail import UserCards


router = APIRouter(prefix='/account')


@router.get('/')
async def get_account_info(request: Request,
                           payload: dict[str, Any]=Depends(depends.get_payload),
                           session: AsyncSession=Depends(db.get_session)):
    """
    Return user info: resources and creditials
    """
    user_id = payload['user_id']
    repo = user_repository.UserRepository(session)
    user = await repo.select_user_by_id(user_id)
    return {
        'id': user_id,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'image': user.image,
        'energy': user.energy,
        'poison': user.poison,
        'makeshift': user.makeshift,
        'cigarettes': user.cigarettes,
        'knife': user.knife,
        'strength': user.strength,
        'authority': user.authority,
        'rubles': user.rubles,
        'sugar': user.sugar,
        'match': user.match,
        'condensed_milk': user.condensed_milk,
        'soap': user.soap,
        'toilet_paper': user.toilet_paper,
        'tickets': user.tickets,
        'chips': user.chips,
        'krisha': user.krisha
    }


@router.put('/', response_model=base.BaseResponse)
async def update_account(account: users_schemas.UpdateAccount,
                         payload: dict[str, Any]=Depends(depends.get_payload),
                         session: AsyncSession=Depends(db.get_session)):
    """
    Update first_name or last_name
    """
    user_id = payload['user_id']

    repo = user_repository.UserRepository(session)
    await repo.update(user_id, {'first_name': account.first_name, 'last_name': account.last_name})

    await session.commit()

    return base.BaseResponse(message='OK').model_dump()


@router.post('/buy_energy', response_model=base.BaseResponse)
async def buy_energy(payload: dict[str, Any]=Depends(depends.get_payload),
                     session: AsyncSession=Depends(db.get_session)):
    user_id = payload['user_id']

    resources_repo = resources_repository.ResourcesRepository(session)
    if not await resources_repo.has_enough_resources(user_id, {'soap': 50}):
        raise HTTPException(400, 'has not enough soap')
    await resources_repo.update_recources(user_id, {'soap': -50})
    
    await resources_repo.update_energy(user_id)

    await session.commit()

    return base.BaseResponse(message='OK').model_dump()


@router.get('/friends')
async def get_friends(limit: int=100,
                      payload: dict[str, Any]=Depends(depends.get_payload),
                      client: aiohttp.ClientSession=Depends(depends.client_session),
                      session: AsyncSession=Depends(db.get_session)):
    """
    Return a rating of your friends
    """
    endpoint = vk.VKEndpoint(client)
    frineds_ids = await endpoint.get_friend(payload['vk_token'])
    frineds_ids = frineds_ids['response']['items']
    repo = user_repository.UserRepository(session)
    friends = await repo.select_friends_rating(limit, frineds_ids)
    friends = [{
            'id': user.id,
            'image': user.image,
            'authority': user.authority
        }
        for user in friends]
    return {
        'data': friends
    }


@router.put('/resources', response_model=base.BaseResponse)
async def add_recources(hash: str,
                        recources: users_schemas.RecourcesRequest,
                        payload: dict[str, Any]=Depends(depends.get_payload),
                        session: AsyncSession=Depends(db.get_session)):
    """
    Add resources to user
    """
    data = recources.model_dump()
    if not utils.hash.compare_hash(hash, data.values()):
        raise exceptions.IncorrectHash
    
    repo = resources_repository.ResourcesRepository(session)
    await repo.update_recources(payload['user_id'], data)
    await session.commit()
    response = base.BaseResponse(message='OK')
    return response.model_dump()


@router.get('/cards', response_model=List[UserCards])
async def get_cards(payload: dict[str, Any]=Depends(depends.get_payload),
                    session: AsyncSession=Depends(db.get_session)):
    """
    Return cards for jails
    """
    user_id = payload['user_id']
    repo = CardsRepository(session)
    cards = await repo.select_jails_cards(user_id)
    return [UserCards(jail_id=card.jail_id,
                 jail_name=card.jail_name,
                 category_id=card.category_id,
                 sugar=card.sugar,
                 cigarettes=card.cigarettes,
                 amount_1=card.amount_1,
                 amount_2=card.amount_2,
                 amount_3=card.amount_3,
                 amount_4=card.amount_4,
                 amount_5=card.amount_5,
                 amount_6=card.amount_6,
                 amount_7=card.amount_7). model_dump()
            for card in cards]
