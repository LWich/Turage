import sqlalchemy as sa
import storage.db as db


class BrigadesNews(db.Base):
    __tablename__ = "brigades_news"
    brigade_id = sa.Column("brigade_id", sa.Integer, primary_key=True)
    news = sa.Column("news", sa.String)
    date = sa.Column("date", sa.Date)