import sqlalchemy as sa

import storage.db as db


class User(db.Base):
    __tablename__ = 'users'
    id = sa.Column('id', sa.Integer, primary_key=True)
    first_name = sa.Column('first_name', sa.String, nullable=False)
    last_name = sa.Column('last_name', sa.String, nullable=False)
    image = sa.Column('image', sa.String, nullable=False)
    has_zapret = sa.Column('has_zapret', sa.Boolean, default=False)
    take_zapret = sa.Column('take_zapret', sa.DateTime)
    zapret_type = sa.Column('zapret_type', sa.Integer, default=0)
    knife_damage = sa.Column('knife_damage', sa.BIGINT, default=30)
    makeshift_damage = sa.Column('makeshift_damage', sa.BIGINT, default=50)
    poison_damage = sa.Column('poison_damage', sa.BIGINT, default=120)
    total_damage = sa.Column('total_damage', sa.BIGINT, default=0)
    quest = sa.Column('quest', sa.Text, default='{"total": 0, "amount": 0, "completed_days": []}')
    interaction = sa.Column('interaction', sa.Text, default='[]')
    talants = sa.Column('talants', sa.Text, default='{"total_talant_points": 0, "talant_points": 0, "stages": [[0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0, 0, 0], [0, 0, 0, 0]]}')
    take_crow = sa.Column('take_crow', sa.DateTime)
    yard_rewards = sa.Column('yard_rewards', sa.DateTime)
    total_spend_energy = sa.Column('total_spend_energy', sa.Integer, default=0)
    krisha = sa.Column('krisha', sa.Text, default='[]')
    last_fight_info = sa.Column('last_fight_info', sa.Text, default='{"status": 0, "info": {}}')
    max_limit = sa.Column('max_limit', sa.Integer, default=6)
    skills = sa.Column('skills', sa.Text, default='{"skill_1": "", "skill_2": "", "skill_3": ""}')
    take_shod_reward = sa.Column('take_shod_reward', sa.Boolean, default=False)
