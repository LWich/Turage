import sqlalchemy as sa

import storage.db as db


class users_and_items(db.Base):
    __tablename__ = 'items_and_users'
    id = sa.Column('id', sa.Integer, primary_key=True, autoincrement=True)
    user_id = sa.Column('user_id', sa.ForeignKey('users.id'), nullable=False, unique=True)
    tattoos = sa.Column('tattoos', sa.Integer, default=0, nullable=False)
    crow = sa.Column('crow', sa.Integer, default=0, nullable=False)
    arm = sa.Column('arm', sa.Integer, default=0, nullable=False)
    hat = sa.Column('hat', sa.Integer, default=0, nullable=False)
    jacket = sa.Column('jacket', sa.Integer, default=0, nullable=False)
    pants = sa.Column('pants', sa.Integer, default=0, nullable=False)
    shoes = sa.Column('shoes', sa.Integer, default=0, nullable=False)
    camera = sa.Column('camera', sa.Integer, default=0, nullable=False)