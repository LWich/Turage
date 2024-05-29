import sqlalchemy as sa
from sqlalchemy.ext.asyncio.session import AsyncSession

from models.cards_category import CardsCategory


class CardsCategoriesRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session: AsyncSession = session

    async def select_categories_ids(self, jail_id: int):
        stmt = sa.select(CardsCategory.id).where(CardsCategory.jail_id == jail_id)
        ids = await self.session.scalars(stmt)
        return ids.all()
    