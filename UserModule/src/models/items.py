import sqlalchemy as sa
import storage.db as db


class Items(db.Base):
    __tablename__ = "items"
    id = sa.Column('id', sa.Integer, primary_key=True, autoincrement=True)
    type = sa.Column('type', sa.String, nullable=False)
    name = sa.Column('name', sa.String, nullable=False)
    image = sa.Column('image', sa.String, nullable=False)
    cost = sa.Column('cost', sa.String, nullable=False)
    damage = sa.Column('damage', sa.Integer, nullable=False, default=0)
    energy = sa.Column('energy', sa.Integer, nullable=False, default=0)
    time = sa.Column('time', sa.Integer, nullable=False, default=0)
