import sqlalchemy as sa

import storage.db as db


class User(db.Base):
    __tablename__ = 'users'
    id = sa.Column('id', sa.Integer, primary_key=True, autoincrement=True)
    first_name = sa.Column('first_name', sa.String, nullable=False)
    last_name = sa.Column('last_name', sa.String, nullable=False)
    image = sa.Column('image', sa.String, nullable=False)
    has_zapret = sa.Column('has_zapret', sa.Boolean)
    take_zapret = sa.Column('take_zapret', sa.DateTime)
    zapret_type = sa.Column('zapret_type', sa.Integer)
    knife_damage = sa.Column('knife_damage', sa.BIGINT)
    makeshift_damage = sa.Column('makeshift_damage', sa.BIGINT)
    poison_damage = sa.Column('poison_damage', sa.BIGINT)
    total_damage = sa.Column('total_damage', sa.BIGINT)
    quest = sa.Column('quest', sa.Text)
    interaction = sa.Column('interaction', sa.Text)
    talants = sa.Column('talants', sa.Text)
    take_crow = sa.Column('take_crow', sa.DateTime)
    yard_rewards = sa.Column('yard_rewards', sa.DateTime)
    total_spend_energy = sa.Column('total_spend_energy', sa.Integer, default=0)
    krisha = sa.Column('krisha', sa.Text)
    last_fight_info = sa.Column('last_fight_info', sa.Text)
    max_limit = sa.Column('max_limit', sa.Integer)
