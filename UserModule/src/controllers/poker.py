import aiohttp
from typing import Any, Dict, Annotated

from sqlalchemy.ext.asyncio.session import AsyncSession

from fastapi import ( APIRouter, Depends, Query, status, HTTPException )
from fastapi.responses import JSONResponse
import json
import utils.depends as depends
import storage.db as db
import repositories.poker as poker_repository
import repositories.resources as resources_repository
import repositories.users_and_items as users_items_repository
import repositories.user as user_repository
from repositories.items import ItemsRepository
from repositories.news import NewsRepository
from repositories.cards_users import CardsUsersRepository
import utils.exceptions as exceptions
import schemas.users as users_schemas
import schemas.base as base
import schemas.cards as cards
from collections import Counter
import random
from datetime import datetime, timedelta
import re

router = APIRouter(prefix='/poker')
DATE_FMT = "%Y-%m-%d"
CROW_ID = 0
KEYS_ID = 1

GRADES = {"J": 11, "Q": 12, "K": 13, "A": 14}
GRADES.update({str(x): x for x in range(2, 11)})

def check_combo(users_cards: str, combo: str) -> bool:
    return sorted(users_cards.split(",")) == sorted(combo.split(","))

def check_street(cards):
    checked = list(map(lambda x: GRADES[x], cards))
    for i in range(len(checked)):
        if checked[i] - checked[0] != i:
            return False
    return True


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
    current_day, = await poker_repo.get_characteristic(user_id, "current_day")
    if in_process:
        return JSONResponse(content=cards.PokerCardsAndChangesResponse(error="game already in process").model_dump(), status_code=status.HTTP_400_BAD_REQUEST)
    if games_today == 45 and current_day == datetime.now().strftime(DATE_FMT) and resource == "soap":
        return JSONResponse(content=cards.PokerCardsAndChangesResponse(error="daily games limit reached").model_dump(), status_code=status.HTTP_400_BAD_REQUEST)
    match resource:
        case "soap":
            enough_soap = await resources_repo.has_enough_resources(user_id, {"soap": 15})
            if not enough_soap:
                return JSONResponse(content=cards.PokerCardsAndChangesResponse(error="not enough soap").model_dump(), status_code=status.HTTP_400_BAD_REQUEST)
            await resources_repo.update_recources(user_id, {"soap": -15})
            if (m := datetime.now().strftime(DATE_FMT)) != current_day:
                games_today = 1
                current_day = m
            else:
                games_today += 1
            await poker_repo.set_characteristic(user_id, current_day=f"'{current_day}'", games_today=games_today)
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
    news_repo = NewsRepository(session)
    table_exists, in_process, games_today, current_day, level = await poker_repo.check_table(user_id)
    if not table_exists or not in_process:
        return JSONResponse(content=cards.AwardResponse(error="game wasn't started").model_dump(), status_code=status.HTTP_400_BAD_REQUEST)
    cards_, = await poker_repo.get_characteristic(user_id, "cards")
    value, suit = list(map(lambda x: x[:-1], cards_.split(","))), list(map(lambda x: x[-1], cards_.split(",")))
    sorted_cards = ",".join(sorted(cards_.split()))
    if re.match("10.,J.,Q.,K.,A.", sorted_cards):
        await items_repo.add_item(user_id, CROW_ID)
        item_, resource_ = CROW_ID, None
        await poker_repo.update_combination(user_id, 9)
    elif len(set(suit)) == 1 and check_street(value):
        await news_repo.add_news('выйграл в покере флеш рояль', user_id)
        keys = await items_repo.get_keys(user_id)
        if keys.active:
            await items_repo.add_days_to_keys(user_id, 180)
        else:
            expires = datetime.today() + timedelta(days=180)
            await items_repo.add_item(user_id, 
                                    KEYS_ID, 
                                    active=True,
                                    expires=expires.strftime('%Y-%m-%d %H:%M:%S'))
        item_, resource_ = KEYS_ID, None
        await poker_repo.update_combination(user_id, 8)
    elif 4 in list(Counter(value).values()):
        await resources_repo.update_recources(user_id, {"soap": 1000})
        await poker_repo.update_combination(user_id, 4)
        item_, resource_ = None, json.dumps({"soap": 1000})
    elif len(set(value)) == 2:
        await resources_repo.update_recources(user_id, {"poison": 50000})
        await poker_repo.update_combination(user_id, 7)
        item_, resource_ = None, json.dumps({"poison": 50000})
    elif len(set(suit)) == 1:
        await resources_repo.update_recources(user_id, {"soap": 100})
        await poker_repo.update_combination(user_id, 2)
        item_, resource_ = None, json.dumps({"soap": 100})
    elif check_street(value):
        await resources_repo.update_recources(user_id, {"makeshift": 20000})
        await poker_repo.update_combination(user_id, 6)
        item_, resource_ = None, json.dumps({"makeshift": 20000})
    elif 3 in list(Counter(value).values()):
        await resources_repo.update_recources(user_id, {"match": 300})
        await poker_repo.update_combination(user_id, 3)
        item_, resource_ = None, json.dumps({"match": 300})
    elif len(set(value)) == 3:
        await resources_repo.update_recources(user_id, {"knife": 10000})
        await poker_repo.update_combination(user_id, 5)
        item_, resource_ = None, json.dumps({"knife": 10000})
    elif len(set(value)) == 4:
        await resources_repo.update_recources(user_id, {"tickets": 50})
        await poker_repo.update_combination(user_id, 1)
        item_, resource_ = None, json.dumps({"tickets": 50})
    else:
        await resources_repo.update_recources(user_id, {"match": 50})
        await poker_repo.update_combination(user_id, 1)
        item_, resource_ = None, json.dumps({"match": 50})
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
    poker_repo = poker_repository.PokerRepository(session)
    user_repo = user_repository.UserRepository(session)
    user_id = await poker_repo.last_best_combination()
    image = ''
    if user_id:
        image = await user_repo.select_image(user_id)
    return JSONResponse(content=base.BaseResponse(message=image).model_dump(), status_code=status.HTTP_200_OK)


@router.get("/level", response_model=base.BaseResponse, description="Returns level of player")
async def get_level(payload: Dict[str, Any] = Depends(depends.get_payload),
              session: AsyncSession = Depends(db.get_session)):
    user_id = payload["user_id"]
    poker_repo = poker_repository.PokerRepository(session)
    exists = await poker_repo.check_table(user_id)
    if not exists[0]:
        return JSONResponse(content=base.BaseResponse(message="0").model_dump(), status_code=status.HTTP_200_OK)
    res = await poker_repo.get_characteristic(user_id, "games_total")
    return JSONResponse(content=base.BaseResponse(message=str(res[0])).model_dump(), status_code=status.HTTP_200_OK)


@router.get("/daily", response_model=base.BaseResponse, description="Returns amount of games played today")
async def get_daily(payload: Dict[str, Any] = Depends(depends.get_payload),
              session: AsyncSession = Depends(db.get_session)):
    user_id = payload["user_id"]
    poker_repo = poker_repository.PokerRepository(session)
    exists = await poker_repo.check_table(user_id)
    if not exists[0]:
        return JSONResponse(content=base.BaseResponse(message="0").model_dump(), status_code=status.HTTP_200_OK)
    games, current_day = await poker_repo.get_characteristic(user_id, "games_today", "current_day")
    if current_day != datetime.now().strftime(DATE_FMT):
        return JSONResponse(content=base.BaseResponse(message="0").model_dump(), status_code=status.HTTP_200_OK)
    return JSONResponse(content=base.BaseResponse(message=str(games)).model_dump(), status_code=status.HTTP_200_OK)


@router.post('/tattoos/{id}', response_model=cards.TattoosResponse)
async def open_tattoos(id: int, 
                       payload: Dict[str, Any] = Depends(depends.get_payload),
                       session: AsyncSession = Depends(db.get_session)):
    """
    Open set of tattoos

    id: 1, ..., 5
    """
    user_id = payload['user_id']
    
    if id not in range(1, 6):
        raise HTTPException(400, 'id not in range')

    items_repo = ItemsRepository(session)
    cards_user_repo = CardsUsersRepository(session)
    user_items_repo = users_items_repository.UsersItemsRepository(session)
    user_repo = user_repository.UserRepository(session)
    resources_repo = resources_repository.ResourcesRepository(session)

    need_match = 500 + 250 * (id - 1)
    if not await resources_repo.has_enough_resources(user_id, {'match': need_match}):
        raise HTTPException(400, 'not enough match')
    
    authority = random.randint(5000, 8000)
    cigarettes = random.randint(30000, 50000)
    sugar = random.randint(10000, 20000)
    type_of_damage = random.choice(['poison', 'knife', 'makeshift'])
    damage = random.randint(5000, 15000)

    item_id = await items_repo.get_by_name(f'tattoo_poker_{id}', 'id')

    await user_items_repo.add_item(user_id, item_id)

    cards_list = []
    for _ in range(random.randint(10, 20)):
        category_id = random.randint(1, 23)
        card_id = random.randint(1, 7)

        await cards_user_repo.add_card(category_id, card_id, user_id)

        cards_list.append([category_id, card_id])

    await user_repo.update_damage(user_id, damage, type_of_damage)
    await resources_repo.update_recources(user_id, {
        'sugar': sugar,
        'cigarettes': cigarettes,
        'authority': authority,
        'match': -need_match
    })

    await session.commit()

    return cards.TattoosResponse(authority=authority, 
                                 cigarettes=cigarettes, 
                                 sugar=sugar,
                                 damage=damage, 
                                 type_of_damage=type_of_damage, 
                                 cards=cards_list).model_dump()
