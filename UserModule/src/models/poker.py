import sqlalchemy as sa
import storage.db as db


class Poker(db.Base):
    __tablename__ = "poker"
    user_id = sa.Column('user_id', sa.Integer, primary_key=True)
    games_total = sa.Column('games_total', sa.Integer, nullable=False, default=0)
    level = sa.Column('level', sa.Integer, nullable=False, default=1)
    games_today = sa.Column('games_today', sa.Integer)
    current_day = sa.Column('current_day', sa.String)
    cards = sa.Column('cards', sa.String, nullable=False)
    changes = sa.Column('changes', sa.Integer, nullable=False)
    in_process = sa.Column('in_process', sa.Boolean)
    combination = sa.Column('combination', sa.Integer)
    last_take_combination = sa.Column('last_take_combination', sa.DateTime)