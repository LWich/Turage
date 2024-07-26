import sqlalchemy as sa
import storage.db as db


class Katala(db.Base):
    __tablename__ = "katala"
    user_id = sa.Column('user_id', sa.Integer, primary_key=True)
    games = sa.Column('games', sa.Integer, nullable=False, default=0)
    level = sa.Column('level', sa.Integer, nullable=False, default=1)
    last_game = sa.Column('last_game', sa.String)
    cards = sa.Column('cards', sa.String, nullable=False)
    changes = sa.Column('changes', sa.Integer, nullable=False)
    in_process = sa.Column('in_process', sa.Boolean)
    last_take_jackpot = sa.Column('last_take_jackpot', sa.DateTime)