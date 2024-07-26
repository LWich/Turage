import aiohttp
from typing import Any, Dict, Annotated

from sqlalchemy.ext.asyncio.session import AsyncSession

from fastapi import ( APIRouter, Depends, status, Query )
from fastapi.responses import JSONResponse
import json
import utils.depends as depends
import storage.db as db
import repositories.resources as resources_repository
import repositories.katala as katala_repository
import repositories.users_and_items as users_items_repository
import repositories.user as user_repository
import schemas.cards as cards
from datetime import datetime
import schemas.base as base
from repositories.quest import QuestRepository
from models.quest import QuestType


DATE_FMT = "%Y-%m-%d"
PRIZES = {"A,A": {"authority": 10000}, "K,K": {"authority": 7000},
          "Q,Q": {"authority": 5000}, "J,J": {"chips": 1},
          "10,10": {"poison": 500}, "9,9": {"makeshift": 500},
          "8,8": {"knife": 500}, "7,7": {"authority": 500},
          "default": {"authority": 50}}
HAT_ID = 3
CARDS_ID = 2
PANTS_ID = 4

router = APIRouter(prefix='/katala')

@router.get("/start", response_model=cards.KatalaCardsAndChangesResponse, description="If successfully started, returns cards and changes; otherwise gives the problem description")
async def start_game(payload: Dict[str, Any] = Depends(depends.get_payload),
                     session: AsyncSession=Depends(db.get_session)):
    user_id = payload["user_id"]
    katala_repo = katala_repository.KatalaRepository(session)
    resources_repo = resources_repository.ResourcesRepository(session)
    user_repo = user_repository.UserRepository(session)
    quest_repo = QuestRepository(session)
    quest = await quest_repo.current_quest()
    table_exists, in_process, last_game, level = await katala_repo.check_table(user_id)
    if not table_exists:
        await katala_repo.setup_table(user_id)
        in_process, last_game, level = False, datetime.now().strftime(DATE_FMT), 1
    if in_process:
        return JSONResponse(content=cards.KatalaCardsAndChangesResponse(error="game already in process").model_dump(), status_code=status.HTTP_400_BAD_REQUEST)
    if last_game == datetime.now().strftime(DATE_FMT):
        if not await resources_repo.has_enough_resources(user_id, {"energy": 50}):
            return JSONResponse(content=cards.KatalaCardsAndChangesResponse(error="not enough energy").model_dump(), status_code=status.HTTP_400_BAD_REQUEST)
        await resources_repo.update_recources(user_id, {"energy": -50})
        await user_repo.update_energy(user_id, 50)
    if quest:
        if quest.type == QuestType.katala.value:
            amount = await user_repo.update_quest_amount(user_id)
            if quest.amount == amount:
                await user_repo.update_total_amount(user_id)
    res = await katala_repo.start_game(user_id, level)
    await katala_repo.set_characteristic(user_id, last_game=f"'{datetime.now().strftime(DATE_FMT)}'")
    response = cards.KatalaCardsAndChangesResponse(**res)
    await session.commit()
    return JSONResponse(content=response.model_dump(), status_code=status.HTTP_200_OK)


@router.get("/stop", response_model=cards.AwardResponse, description="Stops the game and returns awards")
async def stop_game(payload: Dict[str, Any] = Depends(depends.get_payload),
                    session: AsyncSession=Depends(db.get_session)):
    user_id = payload["user_id"]
    katala_repo = katala_repository.KatalaRepository(session)
    resources_repo = resources_repository.ResourcesRepository(session)
    items_repo = users_items_repository.UsersItemsRepository(session)
    table_exists, in_process, last_game, level = await katala_repo.check_table(user_id)
    if not table_exists or not in_process:
        return JSONResponse(content=cards.AwardResponse(error="game wasn't started").model_dump(), status_code=status.HTTP_400_BAD_REQUEST)
    cards_, = await katala_repo.get_characteristic(user_id, "cards")
    cards_ = ",".join(list(map(lambda x: x[:-1], cards_.split(','))))
    match cards_:
        case "A,A":
            await resources_repo.update_recources(user_id, PRIZES["A,A"])
            await items_repo.add_item(user_id, CARDS_ID)
            item_, resource_ = CARDS_ID, json.dumps(PRIZES["A,A"])
            await katala_repo.update_last_jackpot(user_id)
        case "K,K":
            await resources_repo.update_recources(user_id, PRIZES["K,K"])
            await items_repo.add_item(user_id, HAT_ID)
            item_, resource_ = HAT_ID, json.dumps(PRIZES["K,K"])
        case "Q,Q":
            await resources_repo.update_recources(user_id, PRIZES["Q,Q"])
            await items_repo.add_item(user_id, PANTS_ID)
            item_, resource_ = PANTS_ID, json.dumps(PRIZES["Q,Q"])
        case "J,J"|"10,10"|"9,9"|"8,8"|"7,7" as combo:
            await resources_repo.update_recources(user_id, PRIZES[combo])
            item_, resource_ = None, json.dumps(PRIZES[combo])
        case _:
            await resources_repo.update_recources(user_id, PRIZES["default"])
            item_, resource_ = None, json.dumps(PRIZES["default"])
    await katala_repo.stop_game(user_id)
    await session.commit()
    return JSONResponse(content=cards.AwardResponse(item_id=item_, resource=resource_).model_dump(), status_code=status.HTTP_200_OK)


@router.get("/get_game", response_model=cards.KatalaCardsAndChangesResponse, description="Returns information about current game, if it wasn't finished; else returns response 400")
async def get_game(payload: Dict[str, Any] = Depends(depends.get_payload),
                    session: AsyncSession=Depends(db.get_session)):
    user_id = payload["user_id"]
    katala_repo = katala_repository.KatalaRepository(session)
    table_exists, in_process, last_game, level = await katala_repo.check_table(user_id)
    if in_process:
        cards_, changes = await katala_repo.get_characteristic(user_id, "cards", "changes")
        return JSONResponse(content=cards.KatalaCardsAndChangesResponse(cards=cards_, changes=changes).model_dump(), status_code=status.HTTP_200_OK)


@router.get("/switch", response_model=cards.KatalaCardsResponse, description="Switch card with a given number, if enough changes left")
async def switch_card(num: Annotated[int, Query(description="Number of replaced card, 0 or 1")],
                    payload: Dict[str, Any] = Depends(depends.get_payload),
                    session: AsyncSession=Depends(db.get_session)):
    if num not in [0,1]:
        return JSONResponse(content=cards.KatalaCardsResponse(error="Number is not in [0, 1] range").model_dump(), status_code=status.HTTP_400_BAD_REQUEST)
    user_id = payload["user_id"]
    katala_repo = katala_repository.KatalaRepository(session)
    res = await katala_repo.pick_new(user_id, num)
    await session.commit()
    response = cards.KatalaCardsResponse(cards=res.get("cards", ""), error=res.get("error", ""))
    return JSONResponse(content=response.model_dump(), status_code=res.get("code", 200))


@router.get("/player", response_model=base.BaseResponse, description="Returns image of last lyckiest player")
async def get_framed(session: AsyncSession = Depends(db.get_session)):
    user_repo = user_repository.UserRepository(session)
    katala_repo = katala_repository.KatalaRepository(session)
    user_id = await katala_repo.select_user_id_last_jackpot()
    image = ''
    if user_id:
        image = await user_repo.select_image(user_id)
    return JSONResponse(content=base.BaseResponse(message=image).model_dump(), status_code=status.HTTP_200_OK)


@router.get("/level", response_model=base.BaseResponse, description="Returns level of player")
async def get_level(payload: Dict[str, Any] = Depends(depends.get_payload),
              session: AsyncSession = Depends(db.get_session)):
    user_id = payload["user_id"]
    katala_repo = katala_repository.KatalaRepository(session)
    exists = await katala_repo.check_table(user_id)
    if not exists[0]:
        return JSONResponse(content=base.BaseResponse(message="0").model_dump(), status_code=status.HTTP_200_OK)
    res = await katala_repo.get_characteristic(user_id, "games")
    return JSONResponse(content=base.BaseResponse(message=str(res[0])).model_dump(), status_code=status.HTTP_200_OK)


@router.get("/free", response_model=base.BaseResponse, description="Returns if the game is free or not")
async def free(payload: Dict[str, Any] = Depends(depends.get_payload),
              session: AsyncSession = Depends(db.get_session)):
    user_id = payload["user_id"]
    katala_repo = katala_repository.KatalaRepository(session)
    exists = await katala_repo.check_table(user_id)
    if not exists[0]:
        return JSONResponse(content=base.BaseResponse(message="yes").model_dump(), status_code=status.HTTP_200_OK)
    last_game, = await katala_repo.get_characteristic(user_id, "last_game")
    if datetime.now().strftime(DATE_FMT) == last_game:
        return JSONResponse(content=base.BaseResponse(message="no").model_dump(), status_code=status.HTTP_200_OK)
    return JSONResponse(content=base.BaseResponse(message="yes").model_dump(), status_code=status.HTTP_200_OK)