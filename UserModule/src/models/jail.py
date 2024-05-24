import sqlalchemy as sa

import storage.db as db


class Jail(db.Base):
    __tablename__ = 'jails'
    id = sa.Column('id', sa.Integer, primary_key=True, autoincrement=True)
    energy = sa.Column('energy', sa.Integer, default=0)
    image = sa.Column('image', sa.String)
    name = sa.Column('name', sa.String)
    