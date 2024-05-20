import aiohttp
from typing import Any

from sqlalchemy.ext.asyncio.session import AsyncSession

from fastapi import ( APIRouter, Depends )

import lib.vk as vk
import utils.depends as depends
import storage.db as db
import schemas.users as users
import schemas.base as base
import repositories.user as user_repository
import utils.hash
import utils.exceptions as exceptions


router = APIRouter(prefix='/users/account')


@router.get('/')
async def get_account_info(payload: dict[str, Any]=Depends(depends.get_payload),
                           session: AsyncSession=Depends(db.get_session)):
    ...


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


# @router.post('/recources', response_model=base.BaseResponse)
# async def add_recources(hash: str,
#                         recources: users.RecourcesRequest,
#                         payload: dict[str, Any]=Depends(depends.get_payload),
#                         session: AsyncSession=Depends(db.get_session)):
#     """
#     Add resources to user
#     """
#     data = recources.model_dump()
#     if not utils.hash.compare_hash(hash, data.values()):
#         raise exceptions.IncorrectHash
    
#     repo = repository.SQLAlchemyRepository(session)
#     await repo.update_recources(payload['user_id'], data)
#     await session.commit()
#     response = base.BaseResponse(message='OK')
#     return response.model_dump()
