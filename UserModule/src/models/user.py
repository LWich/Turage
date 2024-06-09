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
