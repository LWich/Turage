import sqlalchemy as sa

import storage.db as db


class User(db.Base):
    __tablename__ = 'users'
    id = sa.Column('id', sa.Integer, primary_key=True, autoincrement=True)
    first_name = sa.Column('first_name', sa.String, nullable=False)
    last_name = sa.Column('last_name', sa.String, nullable=False)
    image = sa.Column('image', sa.String, nullable=False)
    has_zapret = sa.Column('has_zapret', sa.Boolean)
    take_zapret = sa.Column('take_zapret', sa.Date)
    zapret_type = sa.Column('zapret_type', sa.Integer)
    knife_damage = sa.Column('knife_damage', sa.Integer)
    makeshift_damage = sa.Column('makeshift_damage', sa.Integer)
    poison_damage = sa.Column('poison_damage', sa.Integer)
    total_damage = sa.Column('total_damage', sa.Integer)
    quest = sa.Column('quest', sa.Text)
    interaction = sa.Column('interaction', sa.Text)
    bosses = sa.Column('bosses', sa.Text)
    talants = sa.Column('talants', sa.Text)
    take_crow = sa.Column('take_crow', sa.DateTime)
    yard_rewards = sa.Column('yard_rewards', sa.DateTime)
    total_spend_energy = sa.Column('total_spend_energy', sa.Integer, default=0)
    krisha = sa.Column('krisha', sa.Text)
    last_fight_status = sa.Column('last_fight_status', sa.Integer)
