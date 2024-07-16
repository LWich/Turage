import sqlalchemy as sa

import storage.db as db
import models.user as user


class Resources(db.Base):
    __tablename__ = 'resources'
    id = sa.Column('id', sa.Integer, primary_key=True, autoincrement=True)
    user_id = sa.Column('user_id', sa.ForeignKey(user.User.id))
    energy = sa.Column('energy', sa.Integer, default=0)
    poison = sa.Column('poison', sa.Integer, default=0)
    makeshift = sa.Column('makeshift', sa.Integer, default=0)
    knife = sa.Column('knife', sa.Integer, default=0)
    strength = sa.Column('strength', sa.BIGINT, default=0)
    cigarettes = sa.Column('cigarettes', sa.Integer, default=0)
    authority = sa.Column('authority', sa.Integer, default=0)
    rubles = sa.Column('rubles', sa.Integer, default=0)
    match = sa.Column('match', sa.Integer)
    sugar = sa.Column('sugar', sa.Integer, default=0)
    condensed_milk = sa.Column('condensed_milk', sa.Integer, default=0)
    soap = sa.Column('soap', sa.Integer, default=0)
    toilet_paper = sa.Column('toilet_paper', sa.Integer, default=0)
    tickets = sa.Column('tickets', sa.Integer, default=0)
    chips = sa.Column('chips', sa.Integer, default=0)
    krisha = sa.Column('krisha', sa.Integer, default=0)
    max_energy = sa.Column('max_energy', sa.Integer, default=100)
