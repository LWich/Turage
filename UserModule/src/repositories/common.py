from typing import List

import sqlalchemy as sa
from sqlalchemy.ext.asyncio.session import AsyncSession

import models.common as common


class CommonRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session: AsyncSession = session

    async def select_commons(self) -> List[common.Common]:
        stmt = sa.select(common.Common)
        scalars = await self.session.scalars(stmt)
        return scalars.all()

    async def select_common_by_id(self, id: int) -> common.Common:
        stmt = sa.select(common.Common) \
            .where(common.Common.id == id)
        scalar = await self.session.scalar(stmt)
        return scalar
    
    async def select_common_price(self, id: int) -> int:
        stmt = sa.select(common.Common.price).where(common.Common.id == id)
        rows = await self.session.execute(stmt)
        return rows.first()[0]
    