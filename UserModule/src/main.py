import logging

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import config
import controllers.account as account
import controllers.users as users
import controllers.common as routing_common
from models import user, users_and_items, resources, common, commons_user
from storage.db import get_engine
import os


def create_tables():
    engine = get_engine()
    user.User.metadata.create_all(engine)
    users_and_items.users_and_items.metadata.create_all(engine)
    resources.Resources.metadata.create_all(engine)
    common.Common.metadata.create_all(engine)
    commons_user.CommonsUser.metadata.create_all(engine)
    engine.dispose()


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

create_tables()
app = FastAPI(debug=config.DEBUG)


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
app.include_router(routing_common.router)


if __name__ == '__main__':
    uvicorn.run(app, host=config.HOST)
    