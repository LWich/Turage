from random import randint, choice
from typing import List
from datetime import datetime, timedelta

from fastapi import ( APIRouter, Depends, HTTPException )

from sqlalchemy.ext.asyncio.session import AsyncSession

import storage.db as db
import utils.depends as depends
from services.cups import generate_cups
from schemas.cups import ( CupsMenuResponse, CupsSessionResponse, CupResponse,
                           CupsResourcesResponse, UserResponse )

from repositories.commons_user import CommonsUserRepository
from repositories.cups_session import CupsSessionRepository
from repositories.resources import ResourcesRepository
from repositories.cups import CupsRepository
from repositories.user import UserRepository
from repositories.users_and_items import UsersItemsRepository
from repositories.items import ItemsRepository


router = APIRouter(
    prefix='/cups'
)


@router.get('/', response_model=CupsMenuResponse)
async def get_menu(payload: dict[str, str]=Depends(depends.get_payload),
                   session: AsyncSession=Depends(db.get_session)):
    """
    Return total days in common "ВОР"
    """
    user_id = payload['user_id']
    cups_session_repo = CupsSessionRepository(session)
    if await cups_session_repo.has_session(user_id):
        return CupsMenuResponse(common_days=-1, has_session=True).model_dump()
    common_user_repo = CommonsUserRepository(session)
    days = await common_user_repo.select_thief_common(user_id)
    if not days:
        days = 0
    else:
        days = days[0]
    return CupsMenuResponse(common_days=days, has_session=False).model_dump()


@router.get('/top', response_model=List[UserResponse])
async def get_cups_top(payload: dict[str, str]=Depends(depends.get_payload),
                       session: AsyncSession=Depends(db.get_session)):
    """
    Return top by total count of games
    """
    repo = CupsRepository(session)

    users = await repo.select_top()

    return [UserResponse(image=user.image, 
                         total_games=user.total_games).model_dump() 
            for user in users]


@router.post('/', response_model=CupsSessionResponse)
async def start_game(payload: dict[str, str]=Depends(depends.get_payload),
                     session: AsyncSession=Depends(db.get_session)):
    """
    Create game session for cups
    """
    user_id = payload['user_id']

    common_user_repo = CommonsUserRepository(session)
    days = await common_user_repo.select_thief_common(user_id)
    if not days:
        raise HTTPException(400, 'can not start')
    else:
        days = days[0]

    if days < 1:
        raise HTTPException(400, 'not enough days')

    cups_repo = CupsRepository(session)
    await cups_repo.setup_cups(user_id)

    cups_session_repo = CupsSessionRepository(session)
    user = await cups_repo.select_last_jackpot()
    image = None 
    if user.jackpot_date:
        image = user.image
    if await cups_session_repo.has_session(user_id):
        cups_session = await cups_session_repo.select_session(user_id)
        return CupsSessionResponse(user_image=image,
                                   cup_1=cups_session.cup_1,
                                   cup_1_is_open=cups_session.cup_1_is_open,
                                   cup_2=cups_session.cup_2,
                                   cup_2_is_open=cups_session.cup_2_is_open,
                                   cup_3=cups_session.cup_3,
                                   cup_3_is_open=cups_session.cup_3_is_open,
                                   cup_4=cups_session.cup_4,
                                   cup_4_is_open=cups_session.cup_4_is_open,
                                   cup_5=cups_session.cup_5,
                                   cup_5_is_open=cups_session.cup_5_is_open,
                                   cup_6=cups_session.cup_6,
                                   cup_6_is_open=cups_session.cup_6_is_open,
                                   cup_7=cups_session.cup_7,
                                   cup_7_is_open=cups_session.cup_7_is_open,
                                   cup_8=cups_session.cup_8,
                                   cup_8_is_open=cups_session.cup_8_is_open,
                                   cup_9=cups_session.cup_9,
                                   cup_9_is_open=cups_session.cup_9_is_open,
                                   cup_10=cups_session.cup_10,
                                   cup_10_is_open=cups_session.cup_10_is_open,
                                   cup_11=cups_session.cup_11,
                                   cup_11_is_open=cups_session.cup_11_is_open,
                                   cup_12=cups_session.cup_12,
                                   cup_12_is_open=cups_session.cup_12_is_open)
 
    cups = generate_cups()
    await cups_session_repo.setup_session(user_id, cups)
    await common_user_repo.subtract_day_from_thief_common(user_id)

    await session.commit()

    return CupsSessionResponse(user_image=user.image,
                               cup_1=cups['cup_1'],
                               cup_2=cups['cup_2'],
                               cup_3=cups['cup_3'],
                               cup_4=cups['cup_4'],
                               cup_5=cups['cup_5'],
                               cup_6=cups['cup_6'],
                               cup_7=cups['cup_7'],
                               cup_8=cups['cup_8'],
                               cup_9=cups['cup_9'],
                               cup_10=cups['cup_10'],
                               cup_11=cups['cup_11'],
                               cup_12=cups['cup_12'])


@router.post('/{id}', response_model=CupResponse)
async def open_cup(id: int,
                   payload: dict[str, str]=Depends(depends.get_payload),
                   session: AsyncSession=Depends(db.get_session)):
    """
    Open cup
    """
    user_id = payload['user_id']

    cups_session_repo = CupsSessionRepository(session)
    if not await cups_session_repo.has_session(user_id):
        raise HTTPException(400, 'you don not have session')
    
    cup_resource = await cups_session_repo.open_cup(id, user_id)

    await session.commit()

    return CupResponse(resource=cup_resource)


@router.delete('/', response_model=CupsResourcesResponse)
async def stop_game(payload: dict[str, str]=Depends(depends.get_payload),
                    session: AsyncSession=Depends(db.get_session)):
    """
    Stop game, get rewards
    """
    user_id = payload['user_id']

    cups_session_repo = CupsSessionRepository(session)
    if not await cups_session_repo.has_session(user_id):
        raise HTTPException(400, 'you don not have session')
    cups_repo = CupsRepository(session)
    user_repo = UserRepository(session)
    user_common_repo = CommonsUserRepository(session)
    user_items_repo = UsersItemsRepository(session)
    items_repo = ItemsRepository(session)

    await cups_repo.increament_games(user_id)

    resources = await cups_session_repo.select_resources(user_id)
    has_x3 = False
    resources_data = {}
    for i in range(0, len(resources), 2):
        if not resources[i]:
            continue
        resource = resources[i+1]
        if resource == 'x3':
            has_x3 = True 
            continue 
        
        if not resources_data.get(resource):
            resources_data[resource] = 0
        
        match resource:
            case 'soap':
                resources_data[resource] += randint(30, 60)
            case 'sugar':
                resources_data['sugar'] += randint(2000, 4000)
            case 'cigarettes': 
                resources_data['cigarettes'] += randint(2000, 4000)
            case 'condensed_milk':
                resources_data['condensed_milk'] += randint(500, 1000)
            case 'toilet_paper':
                resources_data['toilet_paper'] += randint(500, 1000)
            case 'poison':
                resources_data[resource] += randint(2000, 4000)
            case 'knife':
                resources_data[resource] += randint(2000, 4000)
            case 'makeshift':
                resources_data[resource] += randint(2000, 4000)
            case 'keys':
                resources_data[resource] += 1
            case 'common':
                resources_data[resource] += 1 
    
    if has_x3:
        resources_data = {key: value * 3 for key, value in resources_data.items()}
    
    poison = resources_data.get('poison')
    if poison:
        await user_repo.update_damage(user_id, poison, 'poison')
        del resources_data['poison']

    knife = resources_data.get('knife')
    if knife:
        await user_repo.update_damage(user_id, knife, 'knife')
        del resources_data['knife']

    makeshift = resources_data.get('makeshift')
    if makeshift:
        await user_repo.update_damage(user_id, makeshift, 'makeshift')
        del resources_data['makeshift']
    
    common = resources_data.get('common')
    if common:
        days = common * 15
        if not await user_common_repo.has_common(user_id, 4):
            await user_common_repo.insert_common(user_id, 4, days)
        else:
            await user_common_repo.add_days_to_common(user_id, days)
        del resources_data['common']
    
    keys = resources_data.get('keys')
    if keys:
        days = 15 * keys
        keys = await user_items_repo.get_keys(user_id)
        if not (keys and keys.active):
            item_id = await items_repo.get_by_name('keys', 'id')
            expires = datetime.today() + timedelta(days=days)
            await user_items_repo.add_item(user_id,
                                           item_id, 
                                           expires=expires.strftime('%Y-%m-%d %H:%M:%S'),
                                           active=True)
        await user_items_repo.add_days_to_keys(user_id, days)
        del resources_data['keys']
        
    resources_repo = ResourcesRepository(session)
    if len(resources_data.keys()) > 0:
        await resources_repo.update_recources(user_id, resources_data)

    await cups_session_repo.delete_session(user_id)

    await session.commit()
    
    return CupsResourcesResponse(
        cigarettes=resources_data.get('cigarettes', 0),   
        sugar=resources_data.get('sugar', 0),
        soap=resources_data.get('soap', 0),
        condensed_milk=resources_data.get('condensed_milk', 0),
        common=common or 0,
        keys=keys or 0,
        knife=knife or 0,
        makeshift=makeshift or 0,
        poison=poison or 0,
        toilet_paper=resources_data.get('toilet_paper', 0)
    ).model_dump()
