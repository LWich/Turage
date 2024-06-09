import sqlalchemy as sa
import storage.db as db


class users_and_brigades(db.Base):
    __tablename__ = "brigades_and_users"
    user_id = sa.Column("user_id", sa.Integer, primary_key=True)
    brigade_id = sa.Column("brigade_id", sa.Integer)
    role = sa.Column("role", sa.String)