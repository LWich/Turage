import aiohttp
from typing import Any, Dict

from sqlalchemy.ext.asyncio.session import AsyncSession

from fastapi import ( APIRouter, Depends )

import utils.depends as depends
import storage.db as db
import repositories.user as user_repository
import repositories.resources as resources_repository
import repositories.katala as katala_repository
import utils.hash
import utils.exceptions as exceptions
import schemas.users as users_schemas
import schemas.base as base
import random

router = APIRouter(prefix='/katala')

@router.get("/start")
async def start_game(payload: Dict[str, Any] = Depends(depends.get_payload),
                        session: AsyncSession=Depends(db.get_session)):
    user_id = payload["user_id"]
    katala_repo = katala_repository.KatalaRepository(session)
    started, result = await katala_repo.start_game(user_id)
    await session.commit()
    return {"cards": result} if started else {"error": "couldn't start"}


@router.get("/stop")
async def stop_game(payload: Dict[str, Any] = Depends(depends.get_payload),
                        session: AsyncSession=Depends(db.get_session)):
    user_id = payload["user_id"]
    katala_repo = katala_repository.KatalaRepository(session)
    code = await katala_repo.stop_game(user_id)
    if code == 1:
        return {"error": "game wasn't started"} # game wasn't started
    await session.commit()
    return 200


@router.get("/switch")
async def switch_card(num: int,
                    payload: Dict[str, Any] = Depends(depends.get_payload),
                    session: AsyncSession=Depends(db.get_session)):
    if num not in [0, 1]:
        return
    user_id = payload["user_id"]
    katala_repo = katala_repository.KatalaRepository(session)
    code, res = await katala_repo.pick_new(user_id, num)
    if code == 0:
        return {"error": "game not started"} # game wasn't started
    if code == 1:
        return {"error": "no changes"} # no changes left
    await session.commit()
    return res