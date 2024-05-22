import sqlalchemy as sa

import storage.db as db


class Common(db.Base):
    __tablename__ = 'commons'
    id = sa.Column('id', sa.Integer, primary_key=True, autoincrement=True)
    price = sa.Column('price', sa.Integer, default=0)
    energy = sa.Column('energy', sa.Integer, default=0)
    poison = sa.Column('poison', sa.Integer, default=0)
    cigarettes = sa.Column('cigarettes', sa.Integer, default=0)
    makeshift = sa.Column('makeshift', sa.Integer, default=0)
    knife = sa.Column('knife', sa.Integer, default=0)
    strength = sa.Column('strength', sa.Integer, default=0)
    rubles = sa.Column('rubles', sa.Integer, default=0)
    condensed_milk = sa.Column('condensed_milk', sa.Integer, default=0)
    toilet_paper = sa.Column('toilet_paper', sa.Integer, default=0)
    chips = sa.Column('chips', sa.Integer, default=0)
    