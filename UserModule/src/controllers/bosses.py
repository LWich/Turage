from datetime import datetime
from typing import List

from sqlalchemy.ext.asyncio.session import AsyncSession

from fastapi import ( APIRouter, Depends, HTTPException )

from storage.db import get_session
from utils.depends import get_payload

from schemas.bosses import ( BossResponse, BossLevel, BossSessionResponse )

from repositories.boss import BossRepository
from repositories.boss_session import BossSessionRepository
from repositories.boss_user import BossUserRepository
from repositories.boss_keys import BossKeysRepository
from repositories.upgrades import UpgradesRepository
from repositories.user import UserRepository


router = APIRouter(
    prefix='/bosses'
)


@router.get('/', response_model=List[BossResponse])
async def get_bossess(payload=Depends(get_payload),
                      session: AsyncSession=Depends(get_session)):
    """
    Return bosses, their rewards and etc.
    """
    user_id = payload['user_id']

    repo = BossRepository(session)
    bosses = await repo.select_bosses(user_id)
    
    return [BossResponse(id=boss.id,
                         image=boss.image,
                         poison=boss.poison,
                         makeshift=boss.makeshift,
                         knife=boss.knife,
                         toilet_paper=boss.toilet_paper,
                         cigarettes=boss.cigarettes,
                         authority=boss.authority,
                         sugar=boss.sugar,
                         boss_set=boss.boss_set,
                         keys=boss.keys,
                         user_keys=boss.user_keys,
                         victories=boss.victories,
                         achievements_1=boss.achievements_1,
                         achievements_2=boss.achievements_2,
                         achievements_3=boss.achievements_3).model_dump() 
            for boss in bosses]


@router.post('/{id}/session', response_model=BossSessionResponse, status_code=201)
async def start_session(id: int, 
                        req: BossLevel,
                        payload=Depends(get_payload),
                        session: AsyncSession=Depends(get_session)):
    """
    Start fight session, get values like health for boss by his level
    """
    if req.level not in (1, 2, 3):
        raise HTTPException(400, 'unknown boss` level')
    
    user_id = payload['user_id']

    boss_keys_repo = BossKeysRepository(session)
    session_repo = BossSessionRepository(session)
    boss_user_repo = BossUserRepository(session)
    boss_repo = BossRepository(session)
    user_repo = UserRepository(session)

    bosses = await user_repo.select_bosses(user_id)
    if bosses['limit_attacks'] <= 0:
        raise HTTPException(400, 'limit is enough')

    data = None
    if not await session_repo.has_session(id, user_id):
        if not await boss_keys_repo.has_enough_keys(id, user_id):
            raise HTTPException(400, 'user has not enough keys')
        await boss_keys_repo.substract_keys(id, user_id)

        bosses['limit_attacks'] -= 1

        upgrades_repo = UpgradesRepository(session)
        time_upgrades = await upgrades_repo.get_levels(user_id, ['boss_time_soap', 'boss_time_2soap'])
        time_count = time_upgrades.boss_time_soap + time_upgrades.boss_time_2soap

        data = await session_repo.setup_boss_session(id, user_id, req.level, time_count)
    await boss_user_repo.setup_boss_user(id, user_id)
    bosses['last_fight'] = datetime.today().strftime('%Y-%m-%d')
    await user_repo.update_bosses(user_id, bosses)
    
    if data:
        boss = await boss_repo.select_boss(id)
        timestamp = data.time.hour * 3600 + data.time.minute * 60 + data.time.second
        return BossSessionResponse(id=id,
                                   time=timestamp,
                                   health=data.health,
                                   poison=boss.poison,
                                   makeshift=boss.makeshift,
                                   knife=boss.knife
                                ).model_dump()
    
    data = await session_repo.select_boss_data(id, user_id)
    timestamp = data.time.hour * 3600 + data.time.minute * 60 + data.time.second

    await session.commit()

    return BossSessionResponse(id=id,
                               time=timestamp,
                               health=data.health,
                               poison=data.poison,
                               makeshift=data.makeshift,
                               knife=data.knife
                            ).model_dump()
