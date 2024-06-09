import sqlalchemy as sa

import storage.db as db


class BossKeys(db.Base):
    __tablename__ = 'bosses_keys'
    id = sa.Column('id', sa.Integer, primary_key=True, autoincrement=True)
    user_id = sa.Column('user_id', sa.Integer)
    boss_id = sa.Column('boss_id', sa.Integer)
    amount = sa.Column('amount', sa.Integer)
    