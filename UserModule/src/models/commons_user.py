import sqlalchemy as sa

import storage.db as db
import models.user as user
import models.common as common


class CommonsUser(db.Base):
    __tablename__ = 'commons_user'
    id = sa.Column('id', sa.Integer, primary_key=True, autoincrement=True)
    user_id = sa.Column('user_id', sa.ForeignKey(user.User.id))
    common_id = sa.Column('common_id', sa.ForeignKey(common.Common.id))
    deadline = sa.Column('deadline', sa.Date, nullable=False)
    take_date = sa.Column('take_date', sa.Date, nullable=False)
    