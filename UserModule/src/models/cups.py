import sqlalchemy as sa

import storage.db as db


class Cups(db.Base):
    __tablename__ = 'cups'
    id = sa.Column('id', sa.Integer, primary_key=True, autoincrement=True)
    user_id = sa.Column('user_id', sa.Integer)
    total_games = sa.Column('total_games', sa.Integer)
    jackpot_date = sa.Column('jackpot_date', sa.Date)
    