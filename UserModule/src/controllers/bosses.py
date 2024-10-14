import json
from datetime import ( datetime, timedelta )
from typing import List

from sqlalchemy.ext.asyncio.session import AsyncSession

import aiohttp
from fastapi import ( APIRouter, Depends, HTTPException )

from storage.db import get_session
from utils.depends import get_payload

from schemas.bosses import ( BuySkill, BossResponse, BossRewardsResponse, BossSessionRequest, BuyTalantRequest, HasSessionResponse, LastFightInfo, SkillsRespose )
from schemas.base import BaseResponse
import lib.vk as vk
import utils.depends as depends

from repositories.boss import BossRepository
from repositories.boss_session import BossSessionRepository
from repositories.boss_user import BossUserRepository
from repositories.boss_keys import BossKeysRepository
from repositories.items import ItemsRepository
from repositories.upgrades import UpgradesRepository
from repositories.user import UserRepository
from repositories.resources import ResourcesRepository
from repositories.users_and_items import UsersItemsRepository
from repositories.boss_session_hub import BossSessionHubRepository
from repositories.brigades import Brigades
from repositories.boss_session_hub import BossSessionHubRepository


router = APIRouter(
    prefix='/bosses'
)


@router.get('/has_session', response_model=HasSessionResponse)
async def has_session(payload=Depends(get_payload),
                      session: AsyncSession=Depends(get_session),
                      client: aiohttp.ClientSession=Depends(depends.client_session)):
    """
    Has session is 1, has not session 0
    """
    user_id = payload['user_id']

    boss_session_repo = BossSessionRepository(session)
    boss_session_hub_repo = BossSessionHubRepository(session)
    boss_user_repo = BossUserRepository(session)
    user_repo = UserRepository(session)
    brigades_repo = Brigades(session)

    if await boss_session_repo.has_session(user_id):
        session_obj = await boss_session_repo.select_session(user_id)
        hub = await boss_session_hub_repo.select_hub(session_obj.hub_id)
        boss_user = await boss_user_repo.get_boss_user(hub.boss_id, user_id)
        users_ids = []
        if hub.type == 'common':
            endpoint = vk.VKEndpoint(client)
            frineds_ids = await endpoint.get_friend(payload['vk_token'])
            users_ids = frineds_ids['response']['items']
        elif hub.type == 'brigade':
            brigade_id, = await brigades_repo.get_brigade(user_id)
            if not brigade_id:
                raise HTTPException(400, 'has not brigade')
            members = await brigades_repo.get_members(brigade_id)
            users_ids =  list(x.user_id for x in members)
        users_ids.append(user_id)
        users = await boss_session_repo.get_top_damage(users_ids)
        info = {
            'id': hub.boss_id,
            'level': hub.level,
            'top': [{'damage': user.damage, 'image': user.image, 'first_name': user.first_name} for user in users],
            'damage': session_obj.damage,
            'type': hub.type,
            'start_fight': boss_user.start_fight.strftime('%Y-%m-%d %H:%M:%S'),
            'stop_fight': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        if hub.health <= 0:
            await boss_session_hub_repo.delete_hub(session_obj.hub_id)
            last_fight_info = await user_repo.select_json(user_id, 'last_fight_info')
            last_fight_info['status'] = 100
            last_fight_info['info'] = info
            await user_repo.update(user_id, {'last_fight_info': json.dumps(last_fight_info)})
            await session.commit()
            return HasSessionResponse(status=0, boss_id=0, level=0, type='').model_dump()
        else:
            fight_time = boss_user.time
            fight_end = boss_user.start_fight + \
            timedelta(hours=fight_time.hour, 
                      minutes=fight_time.minute, 
                      seconds=fight_time.second)
            current_time = datetime.now()
            if current_time >= fight_end:
                await boss_session_hub_repo.delete_hub(session_obj.hub_id)
                last_fight_info = await user_repo.select_json(user_id, 'last_fight_info')
                last_fight_info['status'] = 102
                last_fight_info['info'] = info
                await user_repo.update(user_id, {'last_fight_info': json.dumps(last_fight_info)})
                await session.commit()
                return HasSessionResponse(status=0, boss_id=0, level=0, type='').model_dump()

        return HasSessionResponse(status=1, boss_id=hub.boss_id, level=hub.level, type=hub.type).model_dump()
    
    return HasSessionResponse(status=0, boss_id=0, level=0, type='').model_dump()


@router.get('/', response_model=List[BossResponse])
async def get_bossess(type: str,
                      payload=Depends(get_payload),
                      session: AsyncSession=Depends(get_session)):
    """
    Return bosses, their rewards and etc.
    """
    user_id = payload['user_id']

    if type not in ('common', 'brigade'):
        raise HTTPException(400, 'wrong type of bosses')

    repo = BossRepository(session)
    boss_keys_repo = BossKeysRepository(session)
    items_repo = ItemsRepository(session)
    user_items_repo = UsersItemsRepository(session)
    user_repo = UserRepository(session)
    boss_user_repo = BossUserRepository(session)
    
    user = await user_repo.select_user_by_id(user_id)

    bosses = await repo.select_bosses(user_id, type)
    
    already_exists = []
    response = []
    krisha = await user_repo.select_krisha(user_id)
    keys_sub = sum([1 in krisha, 2 in krisha])
    for boss in bosses:
        if boss.id in already_exists:
            continue
        amount = 0
        if not await boss_keys_repo.has_boss_keys(boss.id, user_id):
            await boss_keys_repo.setup_boss_keys(boss.id, user_id)
        else:
            boss_keys = await boss_keys_repo.select_boss_keys(boss.id, user_id)
            amount = boss_keys.amount

        already_exists.append(boss.id)

        max_count = -1
        count = -1
        if boss.item_id:
            max_count = await items_repo.get_by_id(boss.item_id, 'max_count')
            item = await user_items_repo.get_item_by_id(user_id, boss.item_id)
            if not item:
                count = 0
            else:
                count = item.amount

        boss_user = await boss_user_repo.get_boss_user(boss.id, user_id)
        limit = user.max_limit
        achievements_1 = 0
        achievements_2 = 0
        achievements_3 = 0
        achievements_4 = 0
        victories = 0
        if boss_user:
            limit = boss_user.boss_limit
            achievements_1 = boss_user.achievements_1
            achievements_2 = boss_user.achievements_2
            achievements_3 = boss_user.achievements_3
            achievements_4 = boss_user.achievements_4
            victories = boss_user.victories
        keys = max(0, boss.keys - keys_sub)

        response.append(BossResponse(id=boss.id,
                                     limit=limit,
                                     max_limit=user.max_limit,
                                     name=boss.name,
                                     max_count=max_count,
                                     count=count,
                                     image=boss.image or '',
                                     image_2=boss.image_2 or '',
                                     image_3=boss.image_3 or '',
                                     image_4=boss.image_4 or '',
                                     poison=boss.poison,
                                     soap=boss.soap,
                                     rubles=boss.rubles,
                                     makeshift=boss.makeshift,
                                     health=boss.health,
                                     knife=boss.knife,
                                     toilet_paper=boss.toilet_paper,
                                     cigarettes=boss.cigarettes,
                                     authority=boss.authority,
                                     sugar=boss.sugar,
                                     keys=keys,
                                     user_keys=amount,
                                     victories=victories,
                                     background=boss.background or '',
                                     achievements_1=achievements_1,
                                     achievements_2=achievements_2,
                                     achievements_3=achievements_3,
                                     achievements_4=achievements_4).model_dump())

    return response


@router.post('/{id}/session', response_model=BaseResponse, status_code=201)
async def start_session(id: int, 
                        req: BossSessionRequest,
                        payload=Depends(get_payload),
                        client: aiohttp.ClientSession=Depends(depends.client_session),
                        session: AsyncSession=Depends(get_session)):
    """
    Start fight session, get values like health for boss by his level
    """
    if req.level not in (1, 2, 3, 4):
        raise HTTPException(400, 'unknown boss` level')
    
    user_id = payload['user_id']

    boss_session_hub = BossSessionHubRepository(session)
    boss_keys_repo = BossKeysRepository(session)
    session_repo = BossSessionRepository(session)
    boss_user_repo = BossUserRepository(session)
    user_repo = UserRepository(session)
    boss_repo = BossRepository(session)
    users_items_repo = UsersItemsRepository(session)
    brigades_repo = Brigades(session)

    users_ids = []
    if req.level != 4:
        if req.type == 'common':
            endpoint = vk.VKEndpoint(client)
            frineds_ids = await endpoint.get_friend(payload['vk_token'])
            users_ids = frineds_ids['response']['items']
        elif req.type == 'brigade':
            brigade_id, = await brigades_repo.get_brigade(user_id)
            if not brigade_id:
                raise HTTPException(400, 'has not brigade')
            members = await brigades_repo.get_members(brigade_id)
            users_ids =  list(x.user_id for x in members)
    else:
        users_ids.append(user_id)

    boss_user = await boss_user_repo.get_boss_user(id, user_id)
    if boss_user and boss_user.boss_limit <= 0:
        raise HTTPException(400, 'limit is enough')
    
    if not boss_user:
        await boss_user_repo.setup_boss_user(id, user_id)
    
    hub_id = await boss_session_hub.has_hub(user_id, users_ids, req.level, req.type, id)
    if not hub_id:
        hub_id = await boss_session_hub.setup_hub(user_id, id, req.level, req.type)
    hub_id = hub_id[0]

    if not await session_repo.has_session(user_id):
        upgrades_repo = UpgradesRepository(session)
        time_upgrades = await upgrades_repo.get_levels(user_id, ['boss_time_soap', 'boss_time_2soap', 'second_boss_time_soap'])
        time_count = 0
        if time_upgrades:
            time_count = sum([time_upgrades.boss_time_soap == 60, time_upgrades.boss_time_2soap == 60])
            time_count += 2 * sum([time_upgrades.second_boss_time_soap == 42])

        talants = await user_repo.select_talants(user_id)
        stages = talants['stages']

        seconds = 2 * 60 * sum([stages[0][5], stages[1][3],stages[5][5], stages[6][3]])

        items = await users_items_repo.get_inventory(user_id)

        for item in items:
            if item.amount == item.max_count: 
                seconds += item.time

        await boss_user_repo.set_time_boss_user(user_id, id, time_count, seconds)

        keys = await users_items_repo.get_keys(user_id)
        if keys and keys.expires:
            if (keys.expires - datetime.today()).days <= 0:
                await users_items_repo.delete_item(user_id, keys.item_id)
        else:
            krisha = await user_repo.select_krisha(user_id)
            keys_sub = sum([1 in krisha, 2 in krisha])
            boss_obj = await boss_repo.select_boss(id)
            if boss_obj.keys != 0 and not await boss_keys_repo.has_enough_keys(id, user_id, keys_sub):
                raise HTTPException(400, 'user has not enough keys')
            await boss_keys_repo.substract_keys(id, user_id)

        
        await boss_user_repo.update_limit(id, user_id, 1)
        users = await session_repo.get_top_damage(users_ids)
        top = [{'damage': user.damage, 'id': user.id, 'image': user.image, 'first_name': user.first_name} for user in users]
        await session_repo.setup_boss_session(user_id, hub_id, json.dumps(top))

    await session.commit()

    return BaseResponse(message='OK').model_dump()


@router.get('/skills', response_model=SkillsRespose)
async def get_skills(payload=Depends(get_payload),
                     session: AsyncSession=Depends(get_session)):
    user_id = payload['user_id']

    user_repo = UserRepository(session)
    skills = await user_repo.select_json(user_id, 'skills')

    response = {}

    for i in range(1, 4):
        response[f'skill_{i}'] = True
        if not skills[f'skill_{i}']:
            response[f'skill_{i}'] = False
            continue
        skill = datetime.strptime(skills[f'skill_{i}'], '%Y-%m-%d %H:%M:%S')
        if (datetime.now() - skill).total_seconds() // 3600 >= 24:
            skills[f'skill_{i}'] = ''
            response[f'skill_{i}'] = False

    await user_repo.update(user_id, {'skills': json.dumps(skills)})

    await session.commit()

    return response


@router.post('/skills', response_model=BaseResponse)
async def buy_skill(req: BuySkill, 
                    payload=Depends(get_payload),
                    session: AsyncSession=Depends(get_session)):
    user_id = payload['user_id']

    if req.skill_id not in (1, 2, 3):
        raise HTTPException(400, 'wrong skill id')

    user_repo = UserRepository(session)
    session_repo = BossSessionRepository(session)
    hub_repo = BossSessionHubRepository(session)

    skills = await user_repo.select_json(user_id, 'skills')

    if req.skill_id == 2:
        session_obj = await session_repo.select_session(user_id)
        hub = await hub_repo.select_hub(session_obj.hub_id)
        await hub_repo.get_damage(session_obj.hub_id, hub.health * 0.25)
    skills[f'skill_{req.skill_id}'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    await user_repo.update(user_id, {'skills': json.dumps(skills)})
    
    await session.commit()

    return BaseResponse(message='OK').model_dump()


@router.get('/{id}/level/{level}', response_model=BossRewardsResponse)
async def get_rewards_by_level(id: int, 
                               level: int, 
                               payload=Depends(get_payload),
                               session: AsyncSession=Depends(get_session)):
    """
    level start from 1 to 4
    """
    user_id = payload['user_id']

    boss_repo = BossRepository(session)
    items_repo = ItemsRepository(session)
    user_items_repo = UsersItemsRepository(session)

    boss = await boss_repo.select_boss(id)
      
    max_count = 0
    count = 0
    if level == 1:
        if boss.item_id:
            max_count = await items_repo.get_by_id(boss.item_id, 'max_count')
            item = await user_items_repo.get_item_by_id(user_id, boss.item_id)
            if not item:
                count = 0
            else:
                count = item.amount
        return BossRewardsResponse(knife=boss.knife,
                                   makeshift=boss.makeshift,
                                   poison=boss.poison,
                                   toilet_paper=boss.toilet_paper,
                                   cigarettes=boss.cigarettes,
                                   authority=boss.authority,
                                   sugar=boss.sugar,
                                   soap=boss.soap,
                                   max_count=max_count,
                                   rubles=boss.rubles,
                                   count=count).model_dump()
    item_id = getattr(boss, f'item_id_{level}')
    if item_id:
        max_count = await items_repo.get_by_id(item_id, 'max_count')
        item = await user_items_repo.get_item_by_id(user_id, item_id)
        if not item:
                count = 0
        else:
            count = item.amount
    return BossRewardsResponse(knife=getattr(boss, f'knife_{level}'),
                               makeshift=getattr(boss, f'makeshift_{level}'),
                               poison=getattr(boss, f'poison_{level}'),
                               toilet_paper=getattr(boss, f'toilet_paper_{level}'),
                               cigarettes=getattr(boss, f'cigarettes_{level}'),
                               authority=getattr(boss, f'authority_{level}'),
                               sugar=getattr(boss, f'sugar_{level}'),
                               soap=getattr(boss, f'soap_{level}'),
                               max_count=max_count,
                               count=count,
                               rubles=getattr(boss, f'rubles_{level}')).model_dump()


@router.get('/talants', response_model=List[int])
async def get_talants(stage: int, 
                      payload=Depends(get_payload),
                      session: AsyncSession=Depends(get_session)):
    user_id = payload['user_id']

    user_repo = UserRepository(session)

    talants = await user_repo.select_talants(user_id)

    return talants['stages'][stage]


@router.post('/talants', response_model=BaseResponse)
async def buy_talants(req: BuyTalantRequest,
                      payload=Depends(get_payload),
                      session: AsyncSession=Depends(get_session)):
    """
    Provide functions for buying new talants
    """
    stage = req.stage
    type = req.talant_type
    user_id = payload['user_id']

    user_repo = UserRepository(session)
    resources_repo = ResourcesRepository(session)
    
    talants = await user_repo.select_talants(user_id)

    need_points = 0
    if stage in (0, 5):
        if type in (0, 1, 2):
            need_points = 10
        elif type in (3, 4, 5):
            need_points = 30
        elif type in (5, 6):
            need_points = 2
        elif type in (7, 8, 9):
            need_points = 20
        else:
            need_points = 20
    elif stage in (1, 6):
        if type in (0, 1, 2):
            need_points = 20
        else:
            need_points = 90
    elif stage in (2, 7):
        if type == 0:
            need_points = 20
        elif type == 1:
            need_points = 30
        elif type == 2:
            need_points = 4
        else:
            need_points = 99
    elif stage in (3, 8):
        if type in (0, 3, 4, 5):
            need_points = 100
        else:
            need_points = 3
    elif stage in (4, 9):
        if type in (0, 1, 2):
            need_points = 35
        else:
            need_points = 3

    value = min(need_points, talants['talant_points'])
    
    if (talants['stages'][stage][type] + value) >= need_points:
        raise HTTPException(400, 'talant is maximum')

    talants['stages'][stage][type] += value
    talants['talant_points'] = min(0, talants['talant_points'] - value)

    if (stage == 0 and type == 6) or (stage == 3 and type == 2) or (stage == 5 and type == 6) or (stage == 8 and type == 2) \
            or (stage == 9 and type == 3):
        await user_repo.plus_field(user_id, 'max_limit', value)
    elif (stage == 0 and type in [3, 4]) or (stage == 2 and type == 3) or (stage == 3 and type == 4) or (stage == 5 and type in [3, 4]) \
            or (stage == 7 and type == 3) or (stage == 8 and type == 4):
        await resources_repo.update_recources(user_id, {'max_energy': value})

    await user_repo.update(user_id, {'talants': json.dumps(talants)})

    await session.commit()

    return BaseResponse(message='OK').model_dump()


@router.get('/last_fight_status', response_model=LastFightInfo)
async def get_fight_status(payload=Depends(get_payload),
                           session: AsyncSession=Depends(get_session)):
    user_id = payload['user_id']

    user_repo = UserRepository(session)
    last_fight_info = await user_repo.select_json(user_id, 'last_fight_info')

    return LastFightInfo(status=last_fight_info['status'],
                         info=last_fight_info['info']).model_dump()


@router.put('/last_fight_status', response_model=BaseResponse)
async def update_fight_status(payload=Depends(get_payload),
                              session: AsyncSession=Depends(get_session)):
    user_id = payload['user_id']

    user_repo = UserRepository(session)
    last_fight_info = await user_repo.select_json(user_id, 'last_fight_info')
    last_fight_info['status'] = 0
    await user_repo.update(user_id, {'last_fight_info': json.dumps(last_fight_info)})

    await session.commit()

    return BaseResponse(message='OK').model_dump()
