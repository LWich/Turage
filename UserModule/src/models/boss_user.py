import sqlalchemy as sa

import storage.db as db


class BossUser(db.Base):
    __tablename__ = 'bosses_users'
    id = sa.Column('id', sa.Integer, primary_key=True, autoincrement=True)
    user_id = sa.Column('user_id', sa.Integer)
    boss_id = sa.Column('boss_id', sa.Integer)
    time = sa.Column('time', sa.Time)
    start_fight = sa.Column('start_fight', sa.DateTime)
    victories = sa.Column('victories', sa.Integer, default=0)
    boss_limit = sa.Column('boss_limit', sa.Integer, default=6)
    achievements_1 = sa.Column('achievements_1', sa.Integer, default=0)
    achievements_2 = sa.Column('achievements_2', sa.Integer, default=0)
    achievements_3 = sa.Column('achievements_3', sa.Integer, default=0)
    achievements_4 = sa.Column('achievements_4', sa.Integer, default=0)
