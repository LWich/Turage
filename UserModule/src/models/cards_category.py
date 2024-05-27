import sqlalchemy as sa

import storage.db as db


class CardsCategory(db.Base):
    __tablename__ = 'cards_categories'
    id = sa.Column('id', sa.Integer, primary_key=True, autoincrement=True)
    jail_id = sa.Column('jail_id', sa.Integer)
    sugar = sa.Column('sugar', sa.Integer, default=0)
    cigarettes = sa.Column('cigarettes', sa.Integer, default=0)
    