from enum import Enum
import sqlalchemy as sa 

import storage.db as db 


class QuestType(Enum):
    katala = 1
    biceps = 2
    balanda = 3
    droji = 4


class Quest(db.Base):
    __tablename__ = 'quests'
    id = sa.Column('id', sa.Integer, primary_key=True)
    name = sa.Column('name', sa.String)
    type = sa.Column('type', sa.Integer)
    date = sa.Column('date', sa.Date)
    amount = sa.Column('amount', sa.Integer)
