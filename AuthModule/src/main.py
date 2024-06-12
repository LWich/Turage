import os
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

import config
from storage.db import get_engine, init_tables
from models import auth as auth_model
import controllers.auth as auth


if not os.path.exists("logs"):
    os.mkdir("logs")

def create_tables():
    engine = get_engine()
    auth_model.AuthSession.metadata.create_all(engine)
    engine.dispose()


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] (%(funcName)s) %(message)s",
    handlers=[
        logging.FileHandler("logs/logs.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_tables()
    yield


create_tables()
app = FastAPI(debug=config.DEBUG, openapi_url="/auth/openapi.json", lifespan=lifespan)

origins = ('*', )

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(auth.router)


if __name__ == '__main__':
    uvicorn.run(app, host=config.HOST, port=config.PORT)
