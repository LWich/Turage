import sqlalchemy as sa

import storage.db as db


class Boss(db.Base):
    __tablename__ = 'bosses'
    id = sa.Column('id', sa.Integer, primary_key=True, autoincrement=True)
    health = sa.Column('health', sa.BigInteger, default=0)
    time = sa.Column('time', sa.Time, nullable=False)
    poison = sa.Column('poison', sa.Integer, default=0)
    makeshift = sa.Column('makeshift', sa.Integer, default=0)
    knife = sa.Column('knife', sa.Integer, default=0)
    cigarettes = sa.Column('cigarettes', sa.Integer, default=0)
    authority = sa.Column('authority', sa.Integer, default=0)
    toilet_paper = sa.Column('toilet_paper', sa.Integer, default=0)
    sugar = sa.Column('sugar', sa.Integer, default=0)
    boss_set = sa.Column('boss_set', sa.Integer, default=0)
    keys = sa.Column('keys', sa.Integer, default=0)
    item_id = sa.Column('item_id', sa.Integer)
    image = sa.Column('image', sa.String)