from typing import Dict
from random import choice

from sqlalchemy.ext.asyncio.session import AsyncSession

from fastapi import ( APIRouter, Depends, HTTPException )

import utils.depends as depends
import storage.db as db
from schemas.seller import SellerResponse
from services.seller import get_reward

from repositories.resources import ResourcesRepository
from repositories.user import UserRepository
from repositories.commons_user import CommonsUserRepository
from repositories.items import ItemsRepository
from repositories.users_and_items import UsersItemsRepository


router = APIRouter(prefix='/seller')


@router.post('/buy', response_model=SellerResponse)
async def buy_secret(payload: Dict = Depends(depends.get_payload),
                     session: AsyncSession = Depends(db.get_session)):
    """
    Buy secret if enough soap
    """
    user_id = payload['user_id']

    resources_repo = ResourcesRepository(session)
    user_repo = UserRepository(session)
    commons_user_repo = CommonsUserRepository(session)
    items_repo = ItemsRepository(session)
    user_items_repo = UsersItemsRepository(session)

    if not await resources_repo.has_enough_resources(user_id, {'soap': 50}):
        raise HTTPException(400, 'user has not enough soap')
    await resources_repo.update_recources(user_id, {'soap': -50})

    item_id = await items_repo.get_by_name('tattoo_baryga', 'id')

    item = await user_items_repo.get_item_by_id(user_id, item_id)
    amount = 0
    if item:
        amount = item.amount

    reward = get_reward()
    if reward['name'] in ('energy', 'soap', 'tickets'):
        await resources_repo.update_recources(user_id, {reward['name']: reward['amount']})
    elif reward['name'] in ('ct', 'sc'):
        resource1 = ''
        resource2 = ''
        if reward['name'] == 'ct':
            resource1 = 'toilet_paper'
            resource2 = 'condensed_milk'
        else:
            resource1 = 'sugar'
            resource2 = 'cigarettes'
        await resources_repo.update_recources(user_id, {resource1: reward['amount'][0], resource2: reward['amount'][1]})
        return SellerResponse(reward1=resource1, value1=reward['amount'][0],
                              reward2=resource2, value2=reward['amount'][1],
                              count_of_set=amount).model_dump()
    elif reward['name'] == 'damage':
        type_damage = choice(['knife', 'poison', 'makeshift'])
        reward['name'] = type_damage
        await user_repo.update_damage(user_id, reward['amount'], type_damage)
    elif reward['name'] == 'common':
        if not await commons_user_repo.has_common(user_id, 4):
            await commons_user_repo.get_user_common_by_id(4, user_id)
        else:
            await commons_user_repo.add_days_to_common(user_id, 30)
    else:
        await user_items_repo.add_item(user_id, item_id)

    await session.commit()

    return SellerResponse(reward1=reward['name'], value1=reward['amount'], reward2='', value2=0, count_of_set=amount).model_dump()
