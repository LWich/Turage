import sqlalchemy as sa

import storage.db as db


class BossSession(db.Base):
    __tablename__ = 'bosses_sessions'
    id = sa.Column('id', sa.Integer, primary_key=True, autoincrement=True)
    user_id = sa.Column('user_id', sa.Integer)
    boss_id = sa.Column('boss_id', sa.Integer)
    health = sa.Column('health', sa.BigInteger, default=0)
    time = sa.Column('time', sa.Time, nullable=False)
    level = sa.Column('level', sa.Integer)
    damage = sa.Column('damage', sa.BIGINT, default=0)
    