import json
from typing import Any, Annotated, Dict
from datetime import datetime, time

from sqlalchemy.ext.asyncio.session import AsyncSession

from fastapi import ( APIRouter, Depends, status, Query, HTTPException, Request )
from fastapi.responses import JSONResponse

import schemas.users as users
import schemas.base as base
import storage.db as db
import utils.depends as depends
from models.quest import QuestType
from repositories.resources import ResourcesRepository
from repositories.user import UserRepository
from repositories.items import ItemsRepository
from repositories.users_and_items import UsersItemsRepository
from repositories.cards_users import CardsUsersRepository
from repositories.commons_user import CommonsUserRepository
from repositories.brigades import Brigades
from repositories.upgrades import UpgradesRepository
from repositories.news import NewsRepository
from repositories.quest import QuestRepository
from schemas import items
from utils.decorators import set_news_format
import aiohttp


router = APIRouter(prefix='/users')


@router.get('/rating')
async def get_users(limit: int=100,
                    session: AsyncSession=Depends(db.get_session)):
    """ 
    Return last 100 users by authority
    """
    repo = UserRepository(session)
    rating = await repo.select_rating(limit)
    rating = [{
            'id': user[0],
            'image': user[1],
            'authority': user[2]
        }
        for user in rating]
    return {
        'data': rating
    }


@router.get('/top_damage')
async def get_top_damage_users(limit: int=100,
                               session: AsyncSession=Depends(db.get_session)):
    """ 
    Return last 100 users by damage
    """
    repo = UserRepository(session)
    rating = await repo.select_damage(limit)
    rating = [{
            'id': user[0],
            'image': user[1],
            'total_damage': user[2]
        }
        for user in rating]
    return {
        'data': rating
    }


@router.get('/add_users')
async def add(ids: str, payload: dict[str, Any]=Depends(depends.get_payload), session: AsyncSession=Depends(db.get_session)):
    vk_token = payload['vk_token']
    user_repo = UserRepository(session)
    async with aiohttp.ClientSession() as session:
        async with session.get(f'https://api.vk.com/method/users.get?access_token=${vk_token}&user_ids=${ids}&fields=photo_200&v=5.199') as response:
            data = await response.json()
            users = data['response']
            for user in users:
                if not await user_repo.is_exists(user['id']):
                    continue
                await user_repo.insert_user(user['id'], user['first_name'], user['last_name'], user['photo_200'])
    await session.commit()


@router.get("/all_items", description="Get items from the shop")
async def all_items(category: Annotated[str, Query(description="Category of items")] = None,
                    payload: dict[str, Any]=Depends(depends.get_payload),
                    session: AsyncSession = Depends(db.get_session)):
    user_id = payload['user_id']

    items_repo = ItemsRepository(session)
    user_items_repo = UsersItemsRepository(session)
    if category is None:
        res = await items_repo.get_all_items()
    else:
        if category == "face":
            res = await items_repo.get_items_by_category(("mouth", "nose", "eyes"))
        else:
            res = await items_repo.get_items_by_category(f"('{category}')")
    ls = list()
    for item in res:
        max_count = await items_repo.get_by_id(item.id, 'max_count')
        item_obj = await user_items_repo.get_item_by_id(user_id, item.id)
        if not item_obj:
            count = 0
        else:
            count = item_obj.amount
        ls.append({"id": item.id, "type": item.type, "name": item.name, "image": item.image,
                "cost": item.cost, "damage": item.damage, "max_count": max_count, "count": count, "energy": item.energy, "time": item.time,
                "acquire_method": item.acquire_method, "description": item.description})
    return ls


@router.get('/top_energy')
async def get_top_energy_users(limit: int=100,
                               session: AsyncSession=Depends(db.get_session)):
    """ 
    Return last 100 users by energy
    """
    repo = UserRepository(session)
    rating = await repo.select_energy(limit)
    rating = [{
            'id': user[0],
            'image': user[1],
            'energy': user[2]
        }
        for user in rating]
    return {
        'data': rating
    }


@router.get('/inventory', description="Method for getting user's inventory, returns list of dictionaries with following keys: id, name, type, amount, active")
async def get_users(payload: dict[str, Any]=Depends(depends.get_payload),
                    session: AsyncSession=Depends(db.get_session)):
    """ 
    Return user's inventory
    """
    user_id = payload['user_id']
    users_items_repo = UsersItemsRepository(session)
    items = await users_items_repo.get_inventory(user_id)
    items_list = [
        {"id": item.id, "name": item.name, "type": item.type, "amount": item.amount, "active": item.active, 'max_count': item.max_count}
        for item in items
    ]
    return {
        'data': items_list
    }


@router.post('/inventory', description="Method for buying items")
async def buy_item(item_id: Annotated[int, Query(description="ID of item which user tries to buy")],
                   payload: dict[str, Any]=Depends(depends.get_payload),
                   session: AsyncSession=Depends(db.get_session)):
    """
    Buy item from shop
    """
    response = base.BaseResponse(message='')
    user_id = payload["user_id"]
    items_repo = ItemsRepository(session)
    src_repo = ResourcesRepository(session)
    users_and_items_repo = UsersItemsRepository(session)
    cost = json.loads(await items_repo.get_by_id(item_id, "cost"))
    if cost and not await src_repo.has_enough_resources(user_id, cost):
        response.message = 'not enough cost'
        return JSONResponse(response.model_dump(), 400)
    if cost:
        cost = {key: -value for key, value in cost.items()}
        await src_repo.update_recources(user_id, cost)
    await users_and_items_repo.add_item(user_id, item_id)
    await session.commit()
    response.message = 'OK'
    return JSONResponse(response.model_dump())


@router.get("/set_active", response_model=base.BaseResponse, description="Tries to set an item active, if it exists in user's inventory")
async def set_active(item_id: Annotated[str, Query(description="ID of item which has to be set active")],
                   payload: dict[str, Any]=Depends(depends.get_payload),
                   session: AsyncSession=Depends(db.get_session)):
    user_id = payload["user_id"]
    users_and_items_repo = UsersItemsRepository(session)
    res = await users_and_items_repo.set_active(user_id, item_id)
    if res:
        return JSONResponse(content=base.BaseResponse(message="OK").model_dump(), status_code=status.HTTP_200_OK)
    return JSONResponse(content=base.BaseResponse(message="User doesn't have this item").model_dump(), status_code=status.HTTP_400_BAD_REQUEST)


@router.get("/set_inactive", response_model=base.BaseResponse, description="Tries to set an item inactive, if it exists in user's inventory and is set")
async def set_inactive(item_id: Annotated[str, Query(description="ID of item which has to be set inactive")],
                   payload: dict[str, Any]=Depends(depends.get_payload),
                   session: AsyncSession=Depends(db.get_session)):
    user_id = payload["user_id"]
    users_and_items_repo = UsersItemsRepository(session)
    res = await users_and_items_repo.set_inactive(user_id, item_id)
    if res:
        return JSONResponse(content=base.BaseResponse(message="OK").model_dump(), status_code=status.HTTP_200_OK)
    return JSONResponse(content=base.BaseResponse(message="User doesn't have this item").model_dump(), status_code=status.HTTP_400_BAD_REQUEST)


@router.post('/', status_code=status.HTTP_201_CREATED, response_model=base.BaseResponse)
async def create_user(user: users.UserRequest,
                      session: AsyncSession=Depends(db.get_session)):
    """
    Create user if not exists
    """
    user_repo = UserRepository(session)
    if not await user_repo.is_exists(user.id):
        resources_repo = ResourcesRepository(session)
        users_cards_repo = CardsUsersRepository(session)
        upgrades_repo = UpgradesRepository(session)

        await user_repo.insert_user(
            user.id,
            user.first_name,
            user.last_name,
            user.image
        )
        
        # ----User Setup---- 
        await users_cards_repo.insert_cards_user(user.id)
        await user_repo.insert_user_items(user.id)
        await resources_repo.insert_resources(user.id)
        await upgrades_repo.setup_table(user.id)
        # ----End User Setup----
    else:
        await user_repo.update(user.id, {
            'image': user.image
        })

    await session.commit()

    return base.BaseResponse(message='OK').model_dump()


@router.get("/brigade", response_model=base.BaseResponse, description="Returns ID of user's brigade")
async def get_brigade(payload: Dict = Depends(depends.get_payload),
                      session: AsyncSession = Depends(db.get_session)):
    user_id = payload["user_id"]
    brigade_repo = Brigades(session)
    res, = await brigade_repo.get_brigade(user_id)
    if res is None:
        res = ""
    return JSONResponse(content=base.BaseResponse(message=str(res)).model_dump(), status_code=status.HTTP_200_OK)


@router.post("/brigade", response_model=base.BaseResponse, description="Attends to given brigade")
async def set_brigade(brigade_id: Annotated[int, Query(description="ID of brigade which user wants to join")],
                      payload: Dict = Depends(depends.get_payload),
                      session: AsyncSession = Depends(db.get_session)):
    user_id = payload["user_id"]
    brigade_repo = Brigades(session)
    resource_repo = ResourcesRepository(session)
    news_repo = NewsRepository(session)
    user_repo = UserRepository(session)
    brigade_info = await brigade_repo.get_brigade_info(brigade_id)
    if brigade_info == (None,):
        return JSONResponse(content=base.BaseResponse(message="No such brigade").model_dump(), status_code=status.HTTP_403_FORBIDDEN)
    if brigade_info.requirements == "":
        reqs = {}
    else:
        reqs = json.loads(brigade_info.requirements)
    if reqs != {} and not await resource_repo.has_enough_resources(user_id, reqs):
        return JSONResponse(content=base.BaseResponse(message="Requirements not satisfied").model_dump(), status_code=status.HTTP_403_FORBIDDEN)
    role, = await brigade_repo.get_role(brigade_id, user_id)
    if role is not None:
        return JSONResponse(content=base.BaseResponse(message="User already in brigade").model_dump(), status_code=status.HTTP_403_FORBIDDEN)
    talents = await brigade_repo.get_levels(brigade_id)
    await resource_repo.update_recources(user_id, {'max_energy': 1 * talents.talent_b})
    await user_repo.plus_field(user_id, 'max_limit', 1 * talents.talent_c)
    await news_repo.add_news('вступил в бригаду', user_id)
    await brigade_repo.user_join(brigade_id, user_id, "attendant")
    await session.commit()
    return JSONResponse(content=base.BaseResponse(message="OK").model_dump(), status_code=status.HTTP_200_OK)


@router.delete("/brigade", response_model=base.BaseResponse, description="User leaves his brigade")
async def delete_brigade(payload: Dict = Depends(depends.get_payload),
                      session: AsyncSession = Depends(db.get_session)):
    user_id = payload["user_id"]
    brigade_repo = Brigades(session)
    user_repo = UserRepository(session)
    resources_repo = ResourcesRepository(session)
    brigade_id, = await brigade_repo.get_brigade(user_id)
    if brigade_id is None:
        return JSONResponse(content=base.BaseResponse(message="User not in brigade").model_dump(), status_code=status.HTTP_400_BAD_REQUEST)
    await brigade_repo.user_leave(user_id, brigade_id)
    left = await brigade_repo.get_members(brigade_id)
    usr = await user_repo.select_user_by_id(user_id)
    await brigade_repo.add_news(brigade_id, f"{usr.first_name} {usr.last_name} вышел из бригады", datetime.now().strftime("%Y-%m-%d"))
    talents = await brigade_repo.get_levels(brigade_id)
    await resources_repo.update_recources(user_id, {'max_energy': -1 * talents.talent_b})
    await user_repo.plus_field(user_id, 'max_limit', -1 * talents.talent_c)
    if len(left) == 0:
        await brigade_repo.delete_brigade(brigade_id)
    await session.commit()
    return JSONResponse(content=base.BaseResponse(message="OK").model_dump(), status_code=status.HTTP_200_OK)


@router.post('/{id}/pump_biceps', response_model=base.BaseResponse)
async def pump_biceps(id: int,
                      payload: dict[str, Any]=Depends(depends.get_payload),
                      session: AsyncSession=Depends(db.get_session)):
    """
    Pump biceps
    """
    user_id = payload['user_id']

    user_repo = UserRepository(session)   
    quest_repo = QuestRepository(session) 
    news_repo = NewsRepository(session)

    quest = await quest_repo.current_quest()

    interaction = await user_repo.select_interaction(user_id)
    if id in interaction:
        raise HTTPException(400, 'already take')
    interaction.append(id)

    await user_repo.update(user_id, {'interaction': json.dumps(interaction)})

    if quest:
        if quest.type == QuestType.biceps.value:
            amount = await user_repo.update_quest_amount(user_id)
            if quest.amount == amount:
                await user_repo.update_total_amount(user_id)

    await news_repo.add_news('качнул бицуху', user_id, id)

    return base.BaseResponse(message='OK').model_dump()


@router.post('/{id}/spit', response_model=base.BaseResponse)
async def spit_to_user(id: int,
                       payload: dict[str, Any]=Depends(depends.get_payload),
                       session: AsyncSession=Depends(db.get_session)):
    """
    Spit to user
    """
    user_id = payload['user_id']

    user_repo = UserRepository(session)    
    resources_repo = ResourcesRepository(session)
    quest_repo = QuestRepository(session) 
    news_repository = NewsRepository(session)

    quest = await quest_repo.current_quest()

    interaction = await user_repo.select_interaction(user_id)
    if id in interaction:
        raise HTTPException(400, 'already take')
    interaction.append(id)
    
    await user_repo.update(user_id, {'interaction': json.dumps(interaction)})
    

    if not await resources_repo.has_enough_resources(id, {'authority': 1000}):
        raise HTTPException(400, 'not enough authority')
    await resources_repo.update_recources(id, {'authority': -1000})

    if quest:
        if quest.type == QuestType.balanda.value:
            amount = await user_repo.update_quest_amount(user_id)
            if quest.amount == amount:
                await user_repo.update_total_amount(user_id)

    await news_repository.add_news('харкнул в баланду', user_id, id)

    await session.commit()

    return base.BaseResponse(message='OK').model_dump()


@router.post('/{id}/toss', response_model=base.BaseResponse)
async def toss_to_user(id: int,
                       request: Request,
                       payload: dict[str, Any]=Depends(depends.get_payload),
                       session: AsyncSession=Depends(db.get_session)):
    """
    Toss to user
    """
    user_id = payload['user_id']

    user_repo = UserRepository(session)   
    resources_repo = ResourcesRepository(session) 
    quest_repo = QuestRepository(session)
    news_repo = NewsRepository(session) 

    quest = await quest_repo.current_quest()

    interaction = await user_repo.select_interaction(user_id)
    if id in interaction:
        raise HTTPException(400, 'already take')
    interaction.append(id)
    
    await user_repo.update(user_id, {'interaction': json.dumps(interaction)})

    if not await resources_repo.has_enough_resources(id, {'strength': 10}):
        raise HTTPException(400, 'not enough strength')
    await resources_repo.update_recources(id, {'strength': -10})

    if quest:
        if quest.type == QuestType.droji.value:
            amount = await user_repo.update_quest_amount(user_id)
            if quest.amount == amount:
                await user_repo.update_total_amount(user_id)

    await news_repo.add_news('подкинул дрожжей в парашу', user_id, id)

    await session.commit()

    return base.BaseResponse(message='OK').model_dump()


@router.get('/{id}', response_model=users.UserInfoResponse)
async def get_user_by_id(id: int,
                         payload: dict[str, Any]=Depends(depends.get_payload),
                         session: AsyncSession=Depends(db.get_session)):
    """
    Get user info by id
    """
    users_repo = UserRepository(session)
    users_items_repo = UsersItemsRepository(session)
    user_commons_repo = CommonsUserRepository(session)

    items = await users_items_repo.get_inventory(id)
    items_list = [
        {"id": item.id, "name": item.name, "type": item.type, "amount": item.amount, "active": item.active}
        for item in items
    ]

    user = await users_repo.select_user_by_id(id)
    commons = await user_commons_repo.get_users_commons(id)
    has_commons = [False] * 4
    for common in commons:
        has_commons[common.common_id-1] = True
    talants = await users_repo.select_talants(id)
    
    keys = await users_items_repo.get_keys(id)

    keys_status = 0

    if keys and keys.active and keys.expires:
        keys_status = 2
    elif keys and not keys.active:
        keys_status = 1

    return users.UserInfoResponse(
        image=user.image,
        first_name=user.first_name,
        last_name=user.last_name,
        talant_points=talants['total_talant_points'],
        inventory=items_list,
        keys_status=keys_status,
        has_commons=has_commons
    ).model_dump()
 