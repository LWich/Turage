import aiohttp
from typing import Any, Dict

from sqlalchemy.ext.asyncio.session import AsyncSession

from fastapi import ( APIRouter, Depends )

import utils.depends as depends
import storage.db as db
import repositories.poker as poker_repository
import repositories.resources as resources_repository
import repositories.users_and_items as users_items_repository
import utils.exceptions as exceptions
import schemas.users as users_schemas
import schemas.base as base
import random
from datetime import datetime

router = APIRouter(prefix='/poker')
DATE_FMT = "%Y-%m-%d"
CROW_ID = 0
KEYS_ID = 1

def check_combo(users_cards: str, combo: str) -> bool:
    return sorted(users_cards.split(",")) == sorted(combo.split(","))


@router.get("/start")
async def start_game(resource: str,
                    payload: Dict[str, Any]=Depends(depends.get_payload),
                    session: AsyncSession=Depends(db.get_session)):
    user_id = payload["user_id"]
    resources_repo = resources_repository.ResourcesRepository(session)
    poker_repo = poker_repository.PokerRepository(session)
    table_exists, in_process, games_today, current_day, level = await poker_repo.check_table(user_id)
    if not table_exists:
        await poker_repo.setup_table(user_id)
        in_process, games_today, current_day, level = False, 0, datetime.now().strftime(DATE_FMT), 1
    if in_process:
        return {"error": "game already in process"}
    if games_today == 45 and current_day == datetime.now().strftime(DATE_FMT):
        return {"error": "daily games limit reached"}
    match resource:
        case "soap":
            enough_soap = await resources_repo.has_enough_resources(user_id, {"soap": 15})
            if not enough_soap:
                return {"error": "not enough soap"}
            await resources_repo.update_recources(user_id, {"soap": -15})
        case "chips":
            enough_chips = await resources_repo.has_enough_resources(user_id, {"chips": 1})
            if not enough_chips:
                return {"error": "not enough chips"}
            await resources_repo.update_recources(user_id, {"chips": -1})
        case _:
            return {"error": "not valid resource"}
    result = await poker_repo.start_game(user_id, level)
    await session.commit()
    return result


@router.get("/stop")
async def stop_game(payload: Dict[str, Any] = Depends(depends.get_payload),
                        session: AsyncSession=Depends(db.get_session)):
    user_id = payload["user_id"]
    resources_repo = resources_repository.ResourcesRepository(session)
    poker_repo = poker_repository.PokerRepository(session)
    items_repo = users_items_repository.UsersItemsRepository(session)
    table_exists, in_process, games_today, current_day, level = await poker_repo.check_table(user_id)
    if not table_exists or not in_process:
        return {"error": "game wasn't started"}
    cards, = await poker_repo.get_characteristic(user_id, "cards")
    if check_combo(cards, "10S,JS,QS,KS,AS"):
        await items_repo.add_item(user_id, CROW_ID)
    elif check_combo(cards, "3S,4S,5S,6S,7S"):
        await items_repo.add_item(user_id, KEYS_ID)
    elif check_combo(cards, "10S,10H,10D,10C,KD"):
        await resources_repo.update_recources(user_id, {"soap": 1000})
    elif check_combo(cards, "7D,7S,JC,JD,JH"):
        await resources_repo.update_recources(user_id, {"poison": 50000})
    elif check_combo(cards, "2S,3S,6S,9S,QS"):
        await resources_repo.update_recources(user_id, {"soap": 100})
    elif check_combo(cards, "6H,7S,8D,9D,10C"):
        await resources_repo.update_recources(user_id, {"makeshift": 20000})
    elif check_combo(cards, "3D,5C,QC,QS,QH"):
        await resources_repo.update_recources(user_id, {"match": 300})
    elif check_combo(cards, "2D,6D,6C,10S,10H"):
        await resources_repo.update_recources(user_id, {"knife": 10000})
    elif check_combo(cards, "6S,8C,8D,9D,QS"):
        await resources_repo.update_recources(user_id, {"tickets": 50})
    elif check_combo(cards, "2S,3D,6H,9D,10C"):
        await resources_repo.update_recources(user_id, {"match": 50})
    await poker_repo.stop_game(user_id)
    await session.commit()


@router.get("/switch")
async def switch_card(num: int,
                    payload: Dict[str, Any] = Depends(depends.get_payload),
                    session: AsyncSession=Depends(db.get_session)):
    if num not in [0,1,2,3,4]:
        return
    user_id = payload["user_id"]
    poker_repo = poker_repository.PokerRepository(session)
    res = await poker_repo.pick_new(user_id, num)
    await session.commit()
    return res