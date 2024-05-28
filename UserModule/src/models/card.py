import sqlalchemy as sa

import storage.db as db


class Card(db.Base):
    __tablename__ = 'cards'
    id = sa.Column('id', sa.Integer, primary_key=True)
    image = sa.Column('image', sa.VARCHAR, nullable=False)
    chance = sa.Column('chance', sa.Numeric(3, 2))
