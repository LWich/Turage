from typing import List

from sqlalchemy.ext.asyncio.session import AsyncSession

from fastapi import ( APIRouter, Depends )

from storage.db import get_session
from schemas.news import NewsResponse
from repositories.news import NewsRepository


router = APIRouter(prefix='/news')


@router.get('/', response_model=List[NewsResponse])
async def get_news(session: AsyncSession=Depends(get_session)):
    """
    Return news
    """
    repo = NewsRepository(session)
    news = await repo.select_news()
    return [
        NewsResponse(text=element.text, 
                     first_name=element.first_name,
                     last_name=element.last_name,
                     image=element.image).model_dump()
        for element in news]
