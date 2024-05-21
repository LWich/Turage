from sqlalchemy.ext.asyncio.session import AsyncSession

from fastapi import ( APIRouter, Depends, status )

import schemas.users as users
import schemas.base as base
import storage.db as db
import repositories.user as user_repository
import repositories.resources as resources_repository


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
    repo = user_repository.UserRepository(session)
    items = await repo.select_resources(user_id)
    resources = [{
            'id': item.user_id,
            'tattoos': item.tattoos,
            'crow': item.crow,
            'arm': item.arm,
            'hat': item.hat,
            'jacket': item.jacket,
            'pants': item.pants,
            'shoes': item.shoes,
            'camera': item.camera
        }
        for item in items]
    return {
        'data': resources
    }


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
