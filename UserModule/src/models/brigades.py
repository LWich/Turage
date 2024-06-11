import sqlalchemy as sa
import storage.db as db


class Brigades(db.Base):
    __tablename__ = "brigades"
    id = sa.Column("id", sa.Integer, primary_key=True)
    name = sa.Column("name", sa.String)
    max_members = sa.Column("max_members", sa.Integer)
    members = sa.Column("members", sa.Integer)
    icon = sa.Column("icon", sa.String)
    arms = sa.Column("arms", sa.String)
    talent_a = sa.Column("talent_a", sa.Integer)
    talent_b = sa.Column("talent_b", sa.Integer)
    talent_c = sa.Column("talent_c", sa.Integer)
    requirements = sa.Column("requirements", sa.String)