import sqlalchemy as sa

from storage.db import Base


class BossSessionHub(Base):
    __tablename__ = 'boss_sessions_hubs'
    id = sa.Column('id', sa.Integer, primary_key=True, autoincrement=True)
    owner_id = sa.Column('owner_id', sa.Integer)
    boss_id = sa.Column('boss_id', sa.Integer)
    health = sa.Column('health', sa.BigInteger, default=0)
    level = sa.Column('level', sa.Integer)
    time = sa.Column('time', sa.Time)
    start_fight = sa.Column('start_fight', sa.DateTime)
    type = sa.Column('type', sa.String)
