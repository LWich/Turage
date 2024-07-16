import json
from typing import Any

from fastapi import ( APIRouter, Depends, HTTPException )

from sqlalchemy.ext.asyncio.session import AsyncSession

import utils.depends as depends
import storage.db as db
from schemas.base import BaseResponse
from schemas.krisha import ( KrishaRequest, KrishaResponse )

from repositories.boss_keys import BossKeysRepository
from repositories.resources import ResourcesRepository
from repositories.user import UserRepository
from repositories.users_and_items import UsersItemsRepository
from repositories.items import ItemsRepository
from repositories.commons_user import CommonsUserRepository


router = APIRouter(prefix='/krisha')


@router.get('/', response_model=KrishaResponse)
async def get_already_taken_rewards(payload: dict[str, Any]=Depends(depends.get_payload),
                                    session: AsyncSession=Depends(db.get_session)):
    user_id = payload['user_id']

    user_repo = UserRepository(session)

    krisha = await user_repo.select_krisha(user_id)

    return KrishaResponse(already_taken=krisha).model_dump()


@router.post('/', response_model=BaseResponse)
async def get_rewards_for_krisha(request: KrishaRequest,
                                 payload: dict[str, Any]=Depends(depends.get_payload),
                                 session: AsyncSession=Depends(db.get_session)):
    """
    ID from 1 to 8
    """

    if request.type not in range(1, 9):
        raise HTTPException(400, 'wrong krisha type it should be in range between 1 and 8')

    user_id = payload['user_id']

    resources_repo = ResourcesRepository(session)
    user_repo = UserRepository(session)
    boss_keys_repo = BossKeysRepository(session)
    items_repo = ItemsRepository(session)
    user_items_repo = UsersItemsRepository(session)
    common_user_repo = CommonsUserRepository(session)

    need_krisha = 1000
    match request.type:
        case 2:
            need_krisha = 2500
        case 3:
            need_krisha = 5000
        case 4:
            need_krisha = 7500
        case 5:
            need_krisha = 10000
        case 6:
            need_krisha = 12500
        case 7:
            need_krisha = 15000
        case 8:
            need_krisha = 20000

    if not await resources_repo.has_enough_resources(user_id, {'krisha': need_krisha}):
        raise HTTPException(400, 'not enough krisha')

    krisha = await user_repo.select_krisha(user_id)
    if request.type in krisha:
        raise HTTPException(400, 'already taken')
    krisha.append(request.type)

    await user_repo.update(user_id, {'krisha': json.dumps(krisha)})

    match request.type:
        case 1:
            await user_repo.update_damage(user_id, 200)
            await boss_keys_repo.get_keys_for_all_bosses(user_id)
            item_id = await items_repo.get_by_name('arms_butterfly', 'id')
            await user_items_repo.add_item(user_id, item_id, 1)
        case 2:
            await user_repo.update_damage(user_id, 200)
            await boss_keys_repo.get_keys_for_all_bosses(user_id)
            item_id = await items_repo.get_by_name('donat_arms_money', 'id')
            await user_items_repo.add_item(user_id, item_id, 1)
        case 3:
            await resources_repo.update_recources(user_id, {'energy': 100, 'max_energy': 100})
            await user_repo.update_damage(user_id, 350)
            item_id = await items_repo.get_by_name('donat_arms_wine', 'id')
            await user_items_repo.add_item(user_id, item_id, 1)
        case 4:
            bosses = await user_repo.select_bosses(user_id)
            bosses['max_limit_attacks'] += 1
            await user_repo.update(user_id, {'bosses': json.dumps(bosses)})
            if not await common_user_repo.has_common(user_id, 4):
                await common_user_repo.insert_common(user_id, 4, 30)
            else:
                await common_user_repo.add_days_to_common(user_id, 30)
            item_id = await items_repo.get_by_name('donat_arms_tarantul', 'id')
            await user_items_repo.add_item(user_id, item_id, 1)
        case 5:
            await resources_repo.update_recources(user_id, {'energy': 300, 'max_energy': 300})
            await user_repo.update_damage(user_id, 1000)
            item_id = await items_repo.get_by_name('donat_arms_chain', 'id')
            await user_items_repo.add_item(user_id, item_id, 1)
        case 6:
            bosses = await user_repo.select_bosses(user_id)
            bosses['max_limit_attacks'] += 1
            await user_repo.update(user_id, {'bosses': json.dumps(bosses)})
            if not await common_user_repo.has_common(user_id, 4):
                await common_user_repo.insert_common(user_id, 4, 30)
            else:
                await common_user_repo.add_days_to_common(user_id, 30)
            item_id = await items_repo.get_by_name('donat_arms_samopal', 'id')
            await user_items_repo.add_item(user_id, item_id, 1)
        case 7:
            await resources_repo.update_recources(user_id, {'energy': 500, 'max_energy': 500})
            await user_repo.update_damage(user_id, 3000)
            item_id = await items_repo.get_by_name('donat_arms_lampa', 'id')
            await user_items_repo.add_item(user_id, item_id, 1)
        case 8:
            await resources_repo.update_recources(user_id, {'energy': 500, 'max_energy': 500})
            await user_repo.update_damage(user_id, 5000)
            bosses = await user_repo.select_bosses(user_id)
            bosses['max_limit_attacks'] += 2
            await user_repo.update(user_id, {'bosses': json.dumps(bosses)})
            if not await common_user_repo.has_common(user_id, 4):
                await common_user_repo.insert_common(user_id, 4, 30)
            else:
                await common_user_repo.add_days_to_common(user_id, 30)
            item_id = await items_repo.get_by_name('donat_arms_popugay', 'id')
            await user_items_repo.add_item(user_id, item_id, 1)

    await session.commit()

    return BaseResponse(message='OK').model_dump()
