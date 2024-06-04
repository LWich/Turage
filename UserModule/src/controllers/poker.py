import aiohttp
from typing import Any, Dict, Annotated

from sqlalchemy.ext.asyncio.session import AsyncSession

from fastapi import ( APIRouter, Depends, Query, status)
from fastapi.responses import JSONResponse
import json
import utils.depends as depends
import storage.db as db
import repositories.poker as poker_repository
import repositories.resources as resources_repository
import repositories.users_and_items as users_items_repository
import repositories.user as user_repository
import utils.exceptions as exceptions
import schemas.users as users_schemas
import schemas.base as base
import schemas.cards as cards
import random
from datetime import datetime

router = APIRouter(prefix='/poker')
DATE_FMT = "%Y-%m-%d"
CROW_ID = 0
KEYS_ID = 1
LAST_AA = ""

def check_combo(users_cards: str, combo: str) -> bool:
    return sorted(users_cards.split(",")) == sorted(combo.split(","))


@router.get("/start", response_model=cards.PokerCardsAndChangesResponse, description="If successfully started, returns cards and changes; otherwise gives the problem description")
async def start_game(resource: Annotated[str, Query(description="Resource, for which game is started, either soap or chips")],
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
        return JSONResponse(content=cards.PokerCardsAndChangesResponse(error="game already in process").model_dump(), status_code=status.HTTP_400_BAD_REQUEST)
    if games_today == 45 and current_day == datetime.now().strftime(DATE_FMT):
        return JSONResponse(content=cards.PokerCardsAndChangesResponse(error="daily games limit reached").model_dump(), status_code=status.HTTP_400_BAD_REQUEST)
    match resource:
        case "soap":
            enough_soap = await resources_repo.has_enough_resources(user_id, {"soap": 15})
            if not enough_soap:
                return JSONResponse(content=cards.PokerCardsAndChangesResponse(error="not enough soap").model_dump(), status_code=status.HTTP_400_BAD_REQUEST)
            await resources_repo.update_recources(user_id, {"soap": -15})
        case "chips":
            enough_chips = await resources_repo.has_enough_resources(user_id, {"chips": 1})
            if not enough_chips:
                return JSONResponse(content=cards.PokerCardsAndChangesResponse(error="not enough chips").model_dump(), status_code=status.HTTP_400_BAD_REQUEST)
            await resources_repo.update_recources(user_id, {"chips": -1})
        case _:
            return JSONResponse(content=cards.PokerCardsAndChangesResponse(error="not valid resource").model_dump(), status_code=status.HTTP_400_BAD_REQUEST)
    result = await poker_repo.start_game(user_id, level)
    response = cards.PokerCardsAndChangesResponse(**result)
    await session.commit()
    return JSONResponse(content=response.model_dump(), status_code=status.HTTP_200_OK)


@router.get("/stop", response_model=cards.AwardResponse)
async def stop_game(payload: Dict[str, Any] = Depends(depends.get_payload),
                        session: AsyncSession=Depends(db.get_session)):
    user_id = payload["user_id"]
    resources_repo = resources_repository.ResourcesRepository(session)
    poker_repo = poker_repository.PokerRepository(session)
    items_repo = users_items_repository.UsersItemsRepository(session)
    table_exists, in_process, games_today, current_day, level = await poker_repo.check_table(user_id)
    if not table_exists or not in_process:
        return JSONResponse(content=cards.AwardResponse(error="game wasn't started").model_dump(), status_code=status.HTTP_400_BAD_REQUEST)
    cards_, = await poker_repo.get_characteristic(user_id, "cards")
    if check_combo(cards_, "10S,JS,QS,KS,AS"):
        await items_repo.add_item(user_id, CROW_ID)
        user_repo = user_repository.UserRepository(session)
        item_, resource_ = CROW_ID, None
        global LAST_AA
        LAST_AA = await user_repo.select_image(user_id)
    elif check_combo(cards_, "3S,4S,5S,6S,7S"):
        await items_repo.add_item(user_id, KEYS_ID)
        item_, resource_ = KEYS_ID, None
    elif check_combo(cards_, "10S,10H,10D,10C,KD"):
        await resources_repo.update_recources(user_id, {"soap": 1000})
        item_, resource_ = None, json.dumps({"soap": 1000})
    elif check_combo(cards_, "7D,7S,JC,JD,JH"):
        await resources_repo.update_recources(user_id, {"poison": 50000})
        item_, resource_ = None, json.dumps({"poison": 50000})
    elif check_combo(cards_, "2S,3S,6S,9S,QS"):
        await resources_repo.update_recources(user_id, {"soap": 100})
        item_, resource_ = None, json.dumps({"soap": 100})
    elif check_combo(cards_, "6H,7S,8D,9D,10C"):
        await resources_repo.update_recources(user_id, {"makeshift": 20000})
        item_, resource_ = None, json.dumps({"makeshift": 20000})
    elif check_combo(cards_, "3D,5C,QC,QS,QH"):
        await resources_repo.update_recources(user_id, {"match": 300})
        item_, resource_ = None, json.dumps({"match": 300})
    elif check_combo(cards_, "2D,6D,6C,10S,10H"):
        await resources_repo.update_recources(user_id, {"knife": 10000})
        item_, resource_ = None, json.dumps({"knife": 10000})
    elif check_combo(cards_, "6S,8C,8D,9D,QS"):
        await resources_repo.update_recources(user_id, {"tickets": 50})
        item_, resource_ = None, json.dumps({"tickets": 50})
    elif check_combo(cards_, "2S,3D,6H,9D,10C"):
        await resources_repo.update_recources(user_id, {"match": 50})
        item_, resource_ = None, json.dumps({"match": 50})
    else:
        item_, resource_ = None, None
    await poker_repo.stop_game(user_id)
    await session.commit()
    return JSONResponse(content=cards.AwardResponse(item_id=item_, resource=resource_).model_dump(), status_code=status.HTTP_200_OK)


@router.get("/switch", response_model=cards.PokerCardsResponse, description="Replaces card with given number, if enough changes left")
async def switch_card(num: Annotated[int, Query(description="Number of replaced card, 0, 1, 2, 3 or 4")],
                    payload: Dict[str, Any] = Depends(depends.get_payload),
                    session: AsyncSession=Depends(db.get_session)):
    if num not in [0,1,2,3,4]:
        return JSONResponse(content=cards.PokerCardsResponse(error="Invalid argument").model_dump(), status_code=status.HTTP_400_BAD_REQUEST)
    user_id = payload["user_id"]
    poker_repo = poker_repository.PokerRepository(session)
    res = await poker_repo.pick_new(user_id, num)
    response = cards.PokerCardsResponse(cards=res.get("cards", ""), error=res.get("error", ""))
    await session.commit()
    return JSONResponse(content=response.model_dump(), status_code=status.HTTP_200_OK)


@router.get("/get_game", response_model=cards.PokerCardsAndChangesResponse, description="Returns information about current game, if it wasn't finished; else returns response 400")
async def get_game(payload: Dict[str, Any] = Depends(depends.get_payload),
                    session: AsyncSession=Depends(db.get_session)):
    user_id = payload["user_id"]
    poker_repo = poker_repository.PokerRepository(session)
    table_exists, in_process, games_today, current_day, level = await poker_repo.check_table(user_id)
    if in_process:
        cards_, changes = await poker_repo.get_characteristic(user_id, "cards", "changes")
        return JSONResponse(content=cards.PokerCardsAndChangesResponse(cards=cards_, changes=changes).model_dump(), status_code=status.HTTP_200_OK)
    return JSONResponse(content=cards.PokerCardsAndChangesResponse(error="No game in process").model_dump(), status_code=status.HTTP_400_BAD_REQUEST)


@router.get("/player", response_model=base.BaseResponse, description="Returns image of last lyckiest player")
async def get_framed(session: AsyncSession = Depends(db.get_session)):
    return JSONResponse(content=base.BaseResponse(message=LAST_AA).model_dump(), status_code=status.HTTP_200_OK)


@router.get("/level", response_model=base.BaseResponse, description="Returns level of player")
async def get_level(payload: Dict[str, Any] = Depends(depends.get_payload),
              session: AsyncSession = Depends(db.get_session)):
    user_id = payload["user_id"]
    katala_repo = poker_repository.PokerRepository(session)
    exists = await katala_repo.check_table(user_id)
    if not exists[0]:
        return JSONResponse(content=base.BaseResponse(message="0").model_dump(), status_code=status.HTTP_200_OK)
    res = await katala_repo.get_characteristic(user_id, "games_total")
    return JSONResponse(content=base.BaseResponse(message=str(res[0])).model_dump(), status_code=status.HTTP_200_OK)