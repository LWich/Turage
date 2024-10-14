import sqlalchemy as sa

import storage.db as db


class BossSession(db.Base):
    __tablename__ = 'bosses_sessions'
    id = sa.Column('id', sa.Integer, primary_key=True, autoincrement=True)
    user_id = sa.Column('user_id', sa.Integer)
    hub_id = sa.Column('hub_id', sa.Integer)
    damage = sa.Column('damage', sa.BIGINT, default=0)
    past_damage = sa.Column('past_damage', sa.TEXT)
    total_knife_damage = sa.Column('total_knife_damage', sa.BIGINT)
    total_poison_damage = sa.Column('total_poison_damage', sa.BIGINT)
    total_makeshift_damage = sa.Column('total_makeshift_damage', sa.BIGINT)
    