from sqlalchemy.ext.asyncio.session import AsyncSession

from fastapi import ( APIRouter, Depends, status )
from typing import Any

import schemas.users as users
import schemas.base as base
import json
import storage.db as db
import repositories.user as user_repository
import repositories.resources as resources_repository
import repositories.items as items_repository
import repositories.users_and_items as users_items_repository
import repositories.resources as resources_repository
import utils.depends as depends
import logging


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] (%(funcName)s) %(message)s",
    handlers=[
        logging.FileHandler("logs/logs.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)


router = APIRouter(prefix='/users')

@router.get('/rating')
async def get_users(limit: int=100,
                    session: AsyncSession=Depends(db.get_session)):
    """ 
    Return last 100 users by authority
    """
    repo = user_repository.UserRepository(session)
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

@router.get('/inventory')
async def get_users(user_id: int,
                    session: AsyncSession=Depends(db.get_session)):
    """ 
    Return user's inventory
    """
    users_items_repo = users_items_repository.UsersItemsRepository(session)
    items_repo = items_repository.ItemsRepository(session)
    items = await users_items_repo.get_inventory(user_id)
    items_list = list()
    for item in items:
        items_list.append({"id": item.id, "name": item.name})
    return {
        'data': items_list
    }


@router.post('/inventory')
async def buy_item(item_name: str,
                    payload: dict[str, Any]=Depends(depends.get_payload),
                    session: AsyncSession=Depends(db.get_session)):
    """
    Buy item from shop
    """
    user_id = payload["user_id"]
    items_repo = items_repository.ItemsRepository(session)
    user_repo = user_repository.UserRepository(session)
    src_repo = resources_repository.ResourcesRepository(session)
    users_and_items_repo = users_items_repository.UsersItemsRepository(session)
    cost = json.loads(await items_repo.get_by_name(item_name, "cost"))
    if not await src_repo.has_enough_resources(user_id, cost):
        logging.info("Not enough")
        return
    cost = {key: -value for key, value in cost.items()}
    await user_repo.update_resourses(user_id, cost)
    item_id = await items_repo.get_by_name(item_name, "id")
    await users_and_items_repo.add_item(user_id, item_id)
    await session.commit()


@router.post('/', status_code=status.HTTP_201_CREATED, response_model=base.BaseResponse)
async def create_user(user: users.UserRequest,
                      session: AsyncSession=Depends(db.get_session)):
    """
    Create user if not exists
    """
    user_repo = user_repository.UserRepository(session)
    if not await user_repo.is_exists(user.id):
        resources_repo = resources_repository.ResourcesRepository(session)
        await user_repo.insert_user(
            user.id,
            user.first_name,
            user.last_name,
            user.image
        )
        await user_repo.insert_user_items(user.id)
        await resources_repo.insert_resources(user.id)
        await session.commit()
    response = base.BaseResponse(message='OK')
    return response.model_dump()
