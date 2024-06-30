import sqlalchemy as sa 

import storage.db as db


class News(db.Base):
    __tablename__ = 'news'
    id = sa.Column('id', sa.Integer, primary_key=True)
    user_id = sa.Column('user_id', sa.Integer)
    text = sa.Column('text', sa.Text)
    datetime = sa.Column('datetime', sa.DateTime)
    receiver = sa.Column('receiver', sa.Integer)
