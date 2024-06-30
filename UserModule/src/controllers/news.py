from typing import ( List, Any )

from sqlalchemy.ext.asyncio.session import AsyncSession

from fastapi import ( APIRouter, Depends )

import utils.depends as depends
from storage.db import get_session
from schemas.news import NewsResponse
from repositories.news import NewsRepository


router = APIRouter(prefix='/news')


@router.get('/', response_model=List[NewsResponse])
async def get_news(payload: dict[str, Any]=Depends(depends.get_payload),
                   session: AsyncSession=Depends(get_session)):
    """
    Return news
    """
    user_id = payload['user_id']

    repo = NewsRepository(session)

    news = await repo.select_news(user_id)
    
    return [
        NewsResponse(text=element.text, 
                     first_name=element.first_name,
                     last_name=element.last_name,
                     image=element.image).model_dump()
        for element in news]
