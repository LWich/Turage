import sqlalchemy as sa
from fastapi_storages import FileSystemStorage
from fastapi_storages.integrations.sqlalchemy import FileType

import storage.db as db
import config 


class Items(db.Base):
    __tablename__ = "items"
    id = sa.Column('id', sa.Integer, primary_key=True, autoincrement=True)
    type = sa.Column('type', sa.String, nullable=False)
    name = sa.Column('name', sa.String, nullable=False)
    image = sa.Column('image', FileType(FileSystemStorage(path=config.MEDIA_PATH)), nullable=False)
    cost = sa.Column('cost', sa.String, nullable=False)
    damage = sa.Column('damage', sa.Integer, nullable=False, default=0)
    energy = sa.Column('energy', sa.Integer, nullable=False, default=0)
    time = sa.Column('time', sa.Integer, nullable=False, default=0)
    max_count = sa.Column('max_count', sa.Integer, default=0)
    acquire_method = sa.Column('acquire_method', sa.String)
    description = sa.Column('description', sa.Text)
