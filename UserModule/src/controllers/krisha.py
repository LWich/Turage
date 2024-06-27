from typing import Any

from fastapi import ( APIRouter, Depends, HTTPException )

from sqlalchemy.ext.asyncio.session import AsyncSession

import utils.depends as depends
import storage.db as db
from schemas.base import BaseResponse

from repositories.boss_keys import BossKeysRepository
from repositories.resources import ResourcesRepository
from repositories.user import UserRepository
from repositories.users_and_items import UsersItemsRepository
from repositories.items import ItemsRepository


router = APIRouter(prefix='/krisha')


@router.post('/', response_model=BaseResponse)
async def get_rewards_for_krisha(payload: dict[str, Any]=Depends(depends.get_payload),
                                 session: AsyncSession=Depends(db.get_session)):
    user_id = payload['user_id']

    resources_repo = ResourcesRepository(session)
    user_repo = UserRepository(session)
    boss_keys_repo = BossKeysRepository(session)
    items_repo = ItemsRepository(session)
    user_items_repo = UsersItemsRepository(session)

    if not await resources_repo.has_enough_resources(user_id, {'krisha': 1000}):
        raise HTTPException(400, 'not enough krisha')

    await resources_repo.update_recources(user_id, {'krisha': -1000})
    await user_repo.update_damage(user_id, 200)
    await boss_keys_repo.get_keys_for_all_bosses(user_id)
    item_id = await items_repo.get_by_name('arms_butterfly', 'id')
    await user_items_repo.add_item(user_id, item_id, 1)

    await session.commit()

    return BaseResponse(message='OK').model_dump()
