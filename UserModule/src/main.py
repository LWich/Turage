import logging
import os

import uvicorn
from fastapi import ( FastAPI, APIRouter )
from fastapi.middleware.cors import CORSMiddleware

import config
import storage.db

import controllers.account as account
import controllers.users as users
import controllers.katala as katala
import controllers.poker as poker
import controllers.common as common
import controllers.jails as jails
import controllers.upgrades as upgrades
import controllers.cups as cups
import controllers.news as news
import controllers.krisha as krisha
import controllers.brigade as brigade
from admin import UserView, UsersCommonView, UsersItemsView, ResourcesView, ItemsView, PokerView, KatalaView, CommonView, AdminAuth
import controllers.bosses as bosses
import controllers.seller as seller
import controllers.quests as quests
import controllers.keys as keys
import controllers.crow as crow
import ws.ws as ws

from admin import ( UserView, UsersCommonView, UsersItemsView, 
                    ResourcesView, ItemsView, PokerView, KatalaView, 
                    CommonView, AdminAuth, BossView, QuestView )

from sqladmin import Admin


if not os.path.exists("logs"):
    os.mkdir("logs")


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] (%(funcName)s) %(message)s",
    handlers=[
        logging.FileHandler("logs/logs.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

app = FastAPI(debug=config.DEBUG, openapi_url="/users/openapi.json")


origins = ('*', )


app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(account.router)
app.include_router(users.router)
yard_router = APIRouter(prefix="/yard")
yard_router.include_router(seller.router)
yard_router.include_router(katala.router)
yard_router.include_router(poker.router)
app.include_router(yard_router)
app.include_router(crow.router)
app.include_router(news.router)
app.include_router(common.router)
app.include_router(jails.router)
app.include_router(upgrades.router)
app.include_router(krisha.router)
app.include_router(cups.router)
app.include_router(brigade.router)
app.include_router(bosses.router)
app.include_router(quests.router)
app.include_router(ws.router)
app.include_router(keys.router)

engine = storage.db.get_engine()
authentication_backend = AdminAuth(secret_key="...")
admin = Admin(app=app, engine=engine, authentication_backend=authentication_backend)
admin.add_view(UserView)
admin.add_view(PokerView)
admin.add_view(KatalaView)
admin.add_view(ResourcesView)
admin.add_view(ItemsView)
admin.add_view(UsersCommonView)
admin.add_view(UsersItemsView)
admin.add_view(CommonView)
admin.add_view(BossView)
admin.add_view(QuestView)


@app.on_event('startup')
async def startup():
    storage.db.init_tables()


if __name__ == '__main__':
    uvicorn.run(app, host=config.HOST, forwarded_allow_ips='*')
    