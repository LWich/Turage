import sqlalchemy as sa
from fastapi_storages import FileSystemStorage
from fastapi_storages.integrations.sqlalchemy import FileType

import config
import storage.db as db


class Boss(db.Base):
    __tablename__ = 'bosses'
    id = sa.Column('id', sa.Integer, primary_key=True, autoincrement=True)
    name = sa.Column('name', sa.String, nullable=False)
    health = sa.Column('health', sa.BigInteger, default=0)
    type = sa.Column('type', sa.String)
    time = sa.Column('time', sa.Time, nullable=False)
    poison = sa.Column('poison', sa.Integer, default=0)
    poison_2 = sa.Column('poison_2', sa.Integer, default=0)
    poison_3 = sa.Column('poison_3', sa.Integer, default=0)
    makeshift = sa.Column('makeshift', sa.Integer, default=0)
    makeshift_2 = sa.Column('makeshift_2', sa.Integer, default=0)
    makeshift_3 = sa.Column('makeshift_3', sa.Integer, default=0)
    knife = sa.Column('knife', sa.Integer, default=0)
    knife_2 = sa.Column('knife_2', sa.Integer, default=0)
    knife_3 = sa.Column('knife_3', sa.Integer, default=0)
    cigarettes = sa.Column('cigarettes', sa.Integer, default=0)
    cigarettes_2 = sa.Column('cigarettes_2', sa.Integer, default=0)
    cigarettes_3 = sa.Column('cigarettes_3', sa.Integer, default=0)
    authority = sa.Column('authority', sa.Integer, default=0)
    authority_2 = sa.Column('authority_2', sa.Integer, default=0)
    authority_3 = sa.Column('authority_3', sa.Integer, default=0)
    rubles = sa.Column('rubles', sa.Integer, default=0)
    soap = sa.Column('soap', sa.Integer, default=0)
    soap_2 = sa.Column('soap_2', sa.Integer, default=0)
    soap_3 = sa.Column('soap_3', sa.Integer, default=0)
    toilet_paper = sa.Column('toilet_paper', sa.Integer, default=0)
    toilet_paper_2 = sa.Column('toilet_paper_2', sa.Integer, default=0)
    toilet_paper_3 = sa.Column('toilet_paper_3', sa.Integer, default=0)
    sugar = sa.Column('sugar', sa.Integer, default=0)
    sugar_2 = sa.Column('sugar_2', sa.Integer, default=0)
    sugar_3 = sa.Column('sugar_3', sa.Integer, default=0)
    keys = sa.Column('keys', sa.Integer, default=0)
    item_id = sa.Column('item_id', sa.Integer)
    item_id_2 = sa.Column('item_id_2', sa.Integer)
    item_id_3 = sa.Column('item_id_3', sa.Integer)
    image = sa.Column('image', FileType(FileSystemStorage(path=config.MEDIA_PATH)))
    background = sa.Column('background', FileType(FileSystemStorage(path=config.MEDIA_PATH)))
