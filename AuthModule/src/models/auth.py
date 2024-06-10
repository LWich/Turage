import sqlalchemy as sa

import storage.db as db


class AuthSession(db.Base):
    __tablename__ = 'auth_sessions'
    id = sa.Column('id', sa.Integer, primary_key=True)
    user_id = sa.Column('user_id', sa.Integer, nullable=False)
    refresh_token = sa.Column('refresh_token', sa.String, nullable=False)
    expires_in = sa.Column('expires_in', sa.Float, nullable=False)
    vk_token = sa.Column('vk_token', sa.String)
    