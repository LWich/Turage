import aiohttp
from typing import Any, Dict

from sqlalchemy.ext.asyncio.session import AsyncSession

from fastapi import ( APIRouter, Depends )

import utils.depends as depends
import storage.db as db
import repositories.resources as resources_repository
import repositories.katala as katala_repository
import repositories.users_and_items as users_items_repository
import utils.exceptions as exceptions
import schemas.users as users_schemas
from datetime import datetime
import schemas.base as base
import random

DATE_FMT = "%Y-%m-%d"
PRIZES = {"A,A": {"authority": 10000}, "K,K": {"authority": 7000},
          "Q,Q": {"authority": 5000}, "J,J": {"tickets": 1},
          "10,10": {"poison": 500}, "9,9": {"makeshift": 500},
          "8,8": {"knife": 500}, "7,7": {"authority": 500},
          "default": {"authority": 50}}
HAT_ID = 3
CARDS_ID = 2
PANTS_ID = 4

router = APIRouter(prefix='/katala')

@router.get("/start")
async def start_game(payload: Dict[str, Any] = Depends(depends.get_payload),
                    session: AsyncSession=Depends(db.get_session)):
    user_id = payload["user_id"]
    katala_repo = katala_repository.KatalaRepository(session)
    resources_repo = resources_repository.ResourcesRepository(session)
    table_exists, in_process, last_game, level = await katala_repo.check_table(user_id)
    if not table_exists:
        await katala_repo.setup_table(user_id)
        in_process, last_game, level = False, datetime.now().strftime(DATE_FMT), 1
    if in_process:
        return {"error": "game already in process"}
    if last_game == datetime.now().strftime(DATE_FMT):
        if not await resources_repo.has_enough_resources(user_id, {"energy": 50}):
            return {"error": "not enough energy"}
        await resources_repo.update_recources(user_id, {"energy": -50})
    res = await katala_repo.start_game(user_id, level)
    await session.commit()
    return res


@router.get("/stop")
async def stop_game(payload: Dict[str, Any] = Depends(depends.get_payload),
                    session: AsyncSession=Depends(db.get_session)):
    user_id = payload["user_id"]
    katala_repo = katala_repository.KatalaRepository(session)
    resources_repo = resources_repository.ResourcesRepository(session)
    items_repo = users_items_repository.UsersItemsRepository(session)
    table_exists, in_process, last_game, level = await katala_repo.check_table(user_id)
    if not table_exists or not in_process:
        return {"error": "game wasn't started"}
    cards, = await katala_repo.get_characteristic(user_id, "cards")
    print(cards)
    cards = ",".join(list(map(lambda x: x[:-1], cards.split(','))))
    match cards:
        case "A,A":
            await resources_repo.update_recources(user_id, PRIZES["A,A"])
            await items_repo.add_item(user_id, CARDS_ID)
        case "K,K":
            await resources_repo.update_recources(user_id, PRIZES["K,K"])
            await items_repo.add_item(user_id, HAT_ID)
        case "Q,Q":
            await resources_repo.update_recources(user_id, PRIZES["Q,Q"])
            await items_repo.add_item(user_id, PANTS_ID)
        case "J,J"|"10,10"|"9,9"|"8,8"|"7,7" as combo:
            await resources_repo.update_recources(user_id, PRIZES[combo])
        case _:
            await resources_repo.update_recources(user_id, PRIZES["default"])
    code = await katala_repo.stop_game(user_id)
    await session.commit()


@router.get("/switch")
async def switch_card(num: int,
                    payload: Dict[str, Any] = Depends(depends.get_payload),
                    session: AsyncSession=Depends(db.get_session)):
    if num not in [0,1]:
        return
    user_id = payload["user_id"]
    katala_repo = katala_repository.KatalaRepository(session)
    res = await katala_repo.pick_new(user_id, num)
    await session.commit()
    return res