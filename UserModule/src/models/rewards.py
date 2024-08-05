import sqlalchemy as sa

from storage.db import Base


class Reward(Base):
    __tablename__ = 'rewards'
    id = sa.Column('id', sa.Integer, primary_key=True)
    soap = sa.Column('soap', sa.BigInteger, default=0)
    damage = sa.Column('damage', sa.BigInteger, default=0)
    