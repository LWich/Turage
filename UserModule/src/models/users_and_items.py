import sqlalchemy as sa

import storage.db as db


class users_and_items(db.Base):
    __tablename__ = 'users_and_items'
    id = sa.Column('id', sa.Integer, primary_key=True, autoincrement=True)
    user_id = sa.Column('user_id', sa.ForeignKey('users.id'), nullable=False, unique=True)
    item_id = sa.Column('item_id', sa.ForeignKey('items.id'), nullable=False, unique=True)
    active = sa.Column('active', sa.Boolean, nullable=False, default=False)