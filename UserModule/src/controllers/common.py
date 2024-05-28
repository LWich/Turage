from typing import Any
from datetime import datetime

from sqlalchemy.ext.asyncio.session import AsyncSession

from fastapi import ( APIRouter, Depends, status )
from fastapi.responses import JSONResponse

import utils.depends as depends
import storage.db as db
import schemas.base as base
import schemas.common as common_schema
import repositories.commons_user as commons_user_repository
import repositories.common as common_repository
import repositories.resources as resources_repository
import models.resources as resources


router = APIRouter(
    prefix='/common'
)


@router.get('/')
async def get_commons(payload: dict[str, Any]=Depends(depends.get_payload),
                      session: AsyncSession=Depends(db.get_session)):
    """
    Return users current commons
    """
    user_id = payload['user_id']
    user_commons_repo = commons_user_repository \
        .CommonsUserRepository(session)
    common_repo = common_repository.CommonRepository(session)
    commons_user_repo = commons_user_repository.CommonsUserRepository(session)
    commons = await common_repo.select_commons()
    user_commons = await user_commons_repo \
        .get_users_commons(user_id)
    user_commons = {user_common.common_id: user_common.deadline 
                    for user_common in user_commons}
    response = {}
    for common in commons:
        days = -1
        is_taked = False
        if common.id in user_commons.keys():
            days = (datetime.combine(user_commons[common.id], datetime.now().time()) 
                    - datetime.today()).days
            take_date = await commons_user_repo.select_take(user_id, common.id)
            if take_date:
                take_days = (datetime.today() - datetime \
                            .combine(take_date, datetime.now().time())).days
                if take_days <= -1:
                    is_taked = True
            if days < 0:
                days = -1
                await user_commons_repo.delete_common(common.id, user_id)
        
        response[common.id] = {
            'days': days,
            'price': common.price,
            'energy': common.energy,
            'poison': common.poison,
            'cigarettes': common.cigarettes,
            'makeshift': common.makeshift,
            'knife': common.knife,
            'strength': common.strength,
            'rubles': common.rubles,
            'condensed_milk': common.condensed_milk,
            'toilet_paper': common.toilet_paper,
            'chips': common.chips,
            'is_taked': is_taked
        }
    await session.commit()
    return response


@router.post('/{id}/take', response_model=common_schema.TakeCommonResponse)
async def take_common(id: int,
                      payload: dict[str, Any]=Depends(depends.get_payload),
                      session: AsyncSession=Depends(db.get_session)):
    """
    Take common
    """
    user_id = payload['user_id']
    body = base.BaseResponse(message='')
    commons_user_repo = commons_user_repository.CommonsUserRepository(session)
    common_repo = common_repository.CommonRepository(session)
    resources_repo = resources_repository.ResourcesRepository(session)
    if not await commons_user_repo.has_common(user_id, id):
        body.message = 'user has not common'
        return JSONResponse(body.model_dump(), 
                            status_code=status.HTTP_302_FOUND)
    take_date = await commons_user_repo.select_take(user_id, id)
    if take_date:
        delta = (datetime.today() - datetime.combine(take_date, datetime.now().time())).days
        if delta < 0:
            body.message = 'you can not take common'
            return JSONResponse(body.model_dump(), 
                                status_code=status.HTTP_302_FOUND)
    common = await common_repo.select_common_by_id(id)
    await resources_repo.update_recources(user_id, {
        'energy': common.energy,
        'poison': common.poison,
        'makeshift': common.makeshift,
        'cigarettes': common.cigarettes,
        'knife': common.knife,
        'strength': common.strength,
        'rubles': common.rubles,
        'condensed_milk': common.condensed_milk,
        'toilet_paper': common.toilet_paper,
        'chips': common.chips
    })
    await commons_user_repo.update_take_common(user_id, id)
    commons_user_repo = commons_user_repository.CommonsUserRepository(session)
    common = await commons_user_repo.get_user_common_by_id(id, user_id)
    days = (datetime.combine(common.deadline, datetime.now().time()) 
                    - datetime.today()).days
    await session.commit()
    return common_schema.TakeCommonResponse(days=days).model_dump()


@router.post('/{id}', response_model=common_schema.BuyCommonResponse)
async def buy_common(id: int,
                     payload: dict[str, Any]=Depends(depends.get_payload),
                     session: AsyncSession=Depends(db.get_session)):
    """
    Buy common
    """
    user_id = payload['user_id']
    body = base.BaseResponse(message='')
    commons_user_repo = commons_user_repository.CommonsUserRepository(session)
    common_repo = common_repository.CommonRepository(session)
    resources_repo = resources_repository.ResourcesRepository(session)
    if await commons_user_repo.has_common(user_id, id):
        body.message = 'user already has common'
        return JSONResponse(body.model_dump(), 
                            status_code=status.HTTP_302_FOUND)
    price = await common_repo.select_common_price(id)
    soap = await resources_repo.select_resources_by_user_id(user_id, resources.Resources.soap)
    if price > soap:
        body.message = 'not enough soap'
        return JSONResponse(body.model_dump(),
                            status_code=status.HTTP_400_BAD_REQUEST)
    await resources_repo.update_recources(user_id, {'soap': -price})
    await commons_user_repo.insert_common(user_id, id)
    await session.commit()
    return JSONResponse(common_schema.BuyCommonResponse(
                            soap=soap-price,
                            days=30,
                        ).model_dump(),
                        status_code=status.HTTP_201_CREATED)
