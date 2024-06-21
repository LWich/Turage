import sqlalchemy as sa
import storage.db as db


class ShodTasks(db.Base):
    __tablename__ = 'shod_tasks'
    id = sa.Column("id", sa.Integer, primary_key=True)
    award = sa.Column("award", sa.Integer)
    description = sa.Column("description", sa.String)
    cost = sa.Column("cost", sa.String)
    time = sa.Column("time", sa.String)


class brigades_and_tasks(db.Base):
    __tablename__ = 'brigades_and_tasks'
    brigade_id = sa.Column("brigade_id", sa.Integer, primary_key=True)
    task_id = sa.Column("task_id", sa.Integer, primary_key=True)
    user_id = sa.Column("user_id", sa.Integer)
    done = sa.Column("done", sa.Boolean)


class ShodEvent(db.Base):
    __tablename__ = 'shod_event'
    id = sa.Column("id", sa.Integer, primary_key=True)
    start_date = sa.Column("start_date", sa.DateTime)
    awards_gathering = sa.Column("awards_gathering", sa.Boolean)