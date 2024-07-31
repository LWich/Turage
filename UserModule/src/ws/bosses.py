import json
from random import randint
from datetime import ( datetime, timedelta )

from sqlalchemy.ext.asyncio.session import AsyncSession

from fastapi import ( WebSocket, WebSocketException, status,
                      APIRouter, Depends )

from storage.db import get_session_maker, get_session
from services.boss import BossObserver
from utils.token import decode_token
from models.resources import Resources

from repositories.boss import BossRepository
from repositories.boss_session import BossSessionRepository
from repositories.boss_user import BossUserRepository
from repositories.resources import ResourcesRepository
from repositories.upgrades import UpgradesRepository
from repositories.user import UserRepository
from repositories.users_and_items import UsersItemsRepository
from repositories.boss_keys import BossKeysRepository
from repositories.users_and_items import UsersItemsRepository
from repositories.boss_session_hub import BossSessionHubRepository


router = APIRouter(prefix='/bosses')


async def calculate_damage(user_id: int, session: AsyncSession):
    repo = UpgradesRepository(session)
    user_repo = UserRepository(session)
    users_items_repo = UsersItemsRepository(session)

    [knife_damage, makeshift_damage, poison_damage] = await user_repo.select_damage_by_user_id(user_id)

    upgrades = await repo.get_levels(user_id, ['damage_knife_sugar', 'damage_knife_2sugar',
                                               'damage_poison_cig', 'damage_poison_2cig', 'damage_poison_3cig',
                                               'damage_makeshift_paper', 'damage_makeshift_2paper',
                                               'second_damage_knife_sugar', 'second_damage_knife_sugar',
                                               'second_damage_makeshift_rubles', 'second_damage_poison_cig', 
                                               'second_damage_makeshift_poison_cig'])

    if upgrades:
        knife_damage += 2500 * sum([upgrades.damage_knife_sugar == 60,
                                    upgrades.damage_knife_2sugar == 60])
        
        poison_damage += 2500 * sum([upgrades.damage_poison_cig == 60,
                                     upgrades.damage_poison_2cig == 60,
                                     upgrades.damage_poison_3cig == 60])
        
        makeshift_damage += 2500 * sum([upgrades.damage_makeshift_paper == 60,
                                        upgrades.damage_makeshift_2paper == 60])

    talants = await user_repo.select_talants(user_id)
    stages = talants['stages']

    stage1 = stages[0]
    if stage1[0] == 10:
        knife_damage += 50
    if stage1[1] == 10:
        makeshift_damage += 50
    if stage1[2] == 10:
        poison_damage += 50
    if stage1[8] == 20:
        knife_damage += 50
    if stage1[9] == 20:
        makeshift_damage += 50
    if stage1[10] == 20:
        poison_damage += 50
    
    stage2 = stages[1]
    if stage2[0] == 20:
        knife_damage += 25
    if stage2[1] == 20:
        makeshift_damage += 25
    if stage2[2] == 20:
        poison_damage += 25

    stage3 = stages[2]
    if stage3[0] == 20:
        poison_damage += 25
    if stage3[1] == 30:
        poison_damage += 25
    if stage3[2] == 4:
        poison_damage += 50

    stage4 = stages[3]
    if stage4[0] == 100:
        knife_damage += 50
        poison_damage += 50
        makeshift_damage += 50
    if stage4[5] == 100:
        poison_damage += 50
        makeshift_damage += 50
        knife_damage += 50

    stage5 = stages[4]
    if stage5[0] == 35:
        knife_damage += 100
    if stage5[1] == 35:
        makeshift_damage += 100
    if stage5[2] == 35:
        poison_damage += 100

    stage6 = stages[5]
    if stage6[0] == 10:
        knife_damage += 50
    if stage6[1] == 10:
        makeshift_damage += 50
    if stage6[2] == 10:
        poison_damage += 50
    if stage6[8] == 20:
        knife_damage += 50
    if stage6[9] == 20:
        makeshift_damage += 50
    if stage6[10] == 20:
        poison_damage += 50

    stage7 = stages[6]
    if stage7[0] == 20:
        knife_damage += 25
    if stage7[1] == 20:
        makeshift_damage += 25
    if stage7[2] == 20:
        poison_damage += 25

    stage8 = stages[7]
    if stage8[0] == 20:
        poison_damage += 25
    if stage8[1] == 30:
        poison_damage += 25
    if stage8[2] == 4:
        poison_damage += 50

    stage9 = stages[8]
    if stage9[0] == 100:
        knife_damage += 50
        poison_damage += 50
        makeshift_damage += 50
    if stage9[5] == 100:
        poison_damage += 50
        makeshift_damage += 50
        knife_damage += 50

    stage10 = stages[9]
    if stage10[0] == 35:
        knife_damage += 100
    if stage10[1] == 35:
        makeshift_damage += 100
    if stage10[2] == 35:
        poison_damage += 100

    items = await users_items_repo.get_inventory(user_id)
    for item in items:
        if item.active:
            knife_damage += item.damage
            poison_damage += item.damage
            makeshift_damage += item.damage

    if upgrades:
        if upgrades.damage_knife_sugar == 42:
            knife_damage += 2500
            makeshift_damage += 2500
            poison_damage += 2500
        
        if upgrades.second_damage_makeshift_poison_cig == 42:
            makeshift_damage += 2500
            poison_damage += 2500

        if upgrades.second_damage_knife_sugar == 42:
            knife_damage += 1000
        
        if upgrades.second_damage_makeshift_rubles == 42:
            makeshift_damage += 1000
        
        if upgrades.second_damage_poison_cig == 42:
            poison_damage += 1000   

    skills = await user_repo.select_json(user_id, 'skills')
    if skills['skill_3']:
        skill = datetime.strptime(skills[f'skill_3'], '%Y-%m-%d %H:%M:%S')
        if (datetime.now() - skill).total_seconds() // 3600 >= 1:
            skills[f'skill_3'] = ''
            await user_repo.update(user_id, {'skills': json.dumps(skills)})
        else:
            poison_damage += 1000
            knife_damage += 1000
            makeshift_damage += 1000

    zapret = await user_repo.get_zapret(user_id)
    zapret_type = zapret.zapret_type
    if zapret_type != 0:
        if zapret.take_zapret and (datetime.now() - zapret.take_zapret).total_seconds() // 3600 < 0:
            await user_repo.update_zapret(user_id)
        else:
            match zapret_type:
                case 1:
                    knife_damage *= 1.5
                case 2:
                    makeshift_damage *= 1.5
                case 3:
                    poison_damage *= 1.5

    return (knife_damage, makeshift_damage, poison_damage)

async def get_info(user_id: int, boss_id: int, session: AsyncSession, data: dict):
    repo = BossSessionRepository(session)
    user_repo = UserRepository(session)
    boss_session_hub = BossSessionHubRepository(session)
    resources_repo = ResourcesRepository(session)
    boss_repo = BossRepository(session)

    [knife_damage, makeshift_damage, poison_damage] = await calculate_damage(user_id, session)
    total_damage = await user_repo.select_user_info_for_boss(user_id)

    talants = await user_repo.select_talants(user_id)

    strength = await resources_repo.select_resources_by_user_id(user_id, Resources.strength)

    session = await repo.select_session(user_id)
    users = await repo.get_top_damage(boss_id, session.hub_id)
    hub = await boss_session_hub.select_hub(session.hub_id)
    top = [{'damage': user.damage, 'id': user.id, 'image': user.image, 'first_name': user.first_name} for user in users]
    
    talant_damage = total_damage
    i = 0
    while talant_damage - 5000 * (1.01 ** (i+1)) > 0:
        talant_damage -= 5000 * (1.01 ** i)
        i += 1

    boss = await boss_repo.select_boss(hub.boss_id)

    cof = 3 * hub.level - 3 if hub.level > 1 else hub.level

    total_talant_points = talants['total_talant_points']
    is_new_point = data.get('is_new_point')
    if is_new_point:
        total_talant_points -= 1
    response = {'id': user_id,
                'health': hub.health,
                'poison': session.poison,
                'top': top,
                'max_hp': boss.health * cof,
                'makeshift': session.makeshift,
                'strength': strength,
                'knife': session.knife,
                'knife_damage': knife_damage, 
                'makeshift_damage': makeshift_damage, 
                'poison_damage': poison_damage,
                'total_talant_points': total_talant_points,
                'talant_points': talants['talant_points'],
                'total_damage': talant_damage,
                'time': hub.time.strftime('%H:%M:%S'),
                'start_time': hub.start_fight.strftime('%Y-%m-%d %H:%M:%S'),
                'need_damage': int(5000 * (1.01 ** total_talant_points))}
    
    return {'data': response}

async def get_damage(user_id: int, boss_id: int, session: AsyncSession, data: dict):
    ability_type = data.get('ability_type')
    ability_id = data.get('ability_id')

    if not ability_type or not ability_id:
        return {'error': 'you forget about ability_type or ability_id'}

    if ability_type not in (1, 2, 3):
        return {'error': 'incorrect ability type'}
    
    boss_session_repo = BossSessionRepository(session)
    resources_repo = ResourcesRepository(session)
    user_repo = UserRepository(session)
    upgrades_repo = UpgradesRepository(session)
    boss_session_hub_repo = BossSessionHubRepository(session)

    [knife_damage, makeshift_damage, poison_damage] = await calculate_damage(user_id, session)
    
    resource = ''
    resource_amount = 10 ** (ability_id - 1)

    talants = await user_repo.select_talants(user_id)
    stages = talants['stages']

    chance = 10
    damage = resource_amount

    upgrades = await upgrades_repo.get_levels(user_id, ['boss_krit_rub', 'boss_krit_2rub', 'boss_krit_3rub'])

    if upgrades:
        chance += 2 * sum([upgrades.boss_krit_rub == 60,
                           upgrades.boss_krit_2rub == 60,
                           upgrades.boss_krit_3rub == 60,
                           stages[0][7] == 2,
                           stages[3][1] == 3,
                           stages[5][7] == 2,
                           stages[8][1] == 3])

    match ability_type:
        case 1:
            damage *= knife_damage
            resource = 'knife'
        case 2:
            damage *= makeshift_damage
            resource = 'makeshift'
        case 3:
            damage *= poison_damage
            resource = 'poison'

    if not await resources_repo.has_enough_resources(user_id, {resource: resource_amount}):
        return {'error': 'user has not enough resource'}
    await resources_repo.update_recources(user_id, {resource: -resource_amount})

    if randint(1, 100) <= chance:
        skills = await user_repo.select_json(user_id, 'skills')

        if not skills['skill_1']:
            damage *= 2
        else:
            skill = datetime.strptime(skills[f'skill_1'], '%Y-%m-%d %H:%M:%S')
            if (datetime.now() - skill).total_seconds() // 3600 >= 1:
                skills[f'skill_1'] = ''
                damage *= 2
                await user_repo.update(user_id, {'skills': json.dumps(skills)})
            else:
                damage *= 4

    talants = await user_repo.select_talants(user_id)

    session_obj = await boss_session_repo.select_session(user_id)
    await boss_session_hub_repo.get_damage(session_obj.hub_id, damage)
    
    await boss_session_repo.update_damage(user_id, damage, resource)
    await boss_session_repo.update_damage(user_id, damage)
    await user_repo.update_total_damage(user_id, damage)

    total_damage = await user_repo.select_user_info_for_boss(user_id)
    sum_damage = damage + total_damage

    current_talant_points = talants['total_talant_points']
    new_points = 0
    while sum_damage >= int(5000 * (1.01 ** new_points)):
        sum_damage -= int(5000 * (1.01 ** new_points))
        new_points += 1
        if current_talant_points < new_points:
            current_talant_points += 1
            talants['total_talant_points'] += 1
            talants['talant_points'] += 1
            data['is_new_point'] = True
    
    await user_repo.update(user_id, {'talants': json.dumps(talants)})

    return await get_info(user_id, boss_id, session, data)
    
async def get_damage_by_kulak(user_id: int, boss_id: int, session: AsyncSession, data: dict):
    session_repo = BossSessionRepository(session)
    resources_repo = ResourcesRepository(session)
    user_repo = UserRepository(session)
    boss_session_hub = BossSessionHubRepository(session)

    strength = await resources_repo.select_resources_by_user_id(user_id, Resources.strength)
    session_obj = await session_repo.select_session(user_id)
    hub = await boss_session_hub.select_hub(session_obj.hub_id)
    damage = min(hub.health, strength)
    await boss_session_hub.get_damage(session_obj.hub_id, damage)
    
    await resources_repo.update_recources(user_id, {'strength': -damage})

    await session_repo.update_damage(user_id, damage)
    await user_repo.update_total_damage(user_id, damage)

    return await get_info(user_id, boss_id, session, data)

async def quit(user_id: int, boss_id: int, session: AsyncSession, data: dict):
    resources_repo = ResourcesRepository(session)

    if not await resources_repo.has_enough_resources(user_id, {'soap': 25}):
        return {'error': 'user has not enough resource'}

    await resources_repo.update_recources(user_id, {'soap': -25})

    return {'message': 'QUIT'}

async def add_time(user_id: int, boss_id: int, session: AsyncSession, data: dict):
    repo = ResourcesRepository(session)
    boss_session_repo = BossSessionRepository(session)
    boss_session_hub_repo = BossSessionHubRepository(session)

    if not await repo.has_enough_resources(user_id, {'soap': 25}):
        return {'error': 'user has not enough resource'}

    session_obj = await boss_session_repo.select_session(user_id)
    await boss_session_hub_repo.add_time(session_obj.hub_id)

    await repo.update_recources(user_id, {'soap': -25})

    return await get_info(user_id, boss_id, session, data)

@router.websocket('/session')
async def websocket_endpoint(websocket: WebSocket,
                             session: AsyncSession=Depends(get_session)):
    access_token = websocket.cookies.get('access_token')
    if not access_token:
        raise WebSocketException(status.WS_1007_INVALID_FRAME_PAYLOAD_DATA)
    try:
        payload = decode_token(access_token)
    except:
        raise WebSocketException(status.WS_1007_INVALID_FRAME_PAYLOAD_DATA)
    
    user_id = payload['user_id']

    boss_session_repo = BossSessionRepository(session)
    boss_session_hub_repo = BossSessionHubRepository(session)

    if not await boss_session_repo.has_session(user_id):
        raise WebSocketException(status.WS_1003_UNSUPPORTED_DATA)
    
    session_obj = await boss_session_repo.select_session(user_id)
    hub = await boss_session_hub_repo.select_hub(session_obj.hub_id)
    id = hub.boss_id

    await websocket.accept()

    observer = BossObserver(user_id, id)

    observer.add_command('get_info', get_info)
    observer.add_command('get_damage', get_damage)
    observer.add_command('get_damage_by_kulak', get_damage_by_kulak)
    observer.add_command('quit', quit)
    observer.add_command('add_time', add_time)
    
    health = float('inf')

    start_time = None
    fight_time = None
    fight_status = True

    top = []

    message = ''
    while health > 0 and fight_status:
        async with get_session_maker().begin() as session:
            data = await websocket.receive_json()
            command = data.get('command')
            data = data.get('data')
            if not command:
                raise WebSocketException(code=status.WS_1003_UNSUPPORTED_DATA)

            response = await observer.route_command(command, data, session)

            data = response.get('data')
            if data:
                health = data.get('health')
                top = data.get('top')

                start_time = datetime.strptime(data.get('start_time'), "%Y-%m-%d %H:%M:%S")
                fight_time = datetime.strptime(data.get('time'), '%H:%M:%S').time()

            current_time = datetime.now()
            if start_time and fight_time:
                fight_end = start_time + \
                    timedelta(hours=fight_time.hour, 
                            minutes=fight_time.minute, 
                            seconds=fight_time.second)
                if current_time >= fight_end:
                    fight_status = False

            response_dump = json.dumps(response)
            await websocket.send_json(response_dump)

            message = response.get('message')
            if message is not None and message == 'QUIT':
                break
            
            await session.commit()

    async with get_session_maker().begin() as session:
        boss_session_repo = BossSessionRepository(session)
        boss_user_repo = BossUserRepository(session)
        boss_repo = BossRepository(session)
        user_repo = UserRepository(session)
        resources_repo = ResourcesRepository(session)
        users_items_repo = UsersItemsRepository(session)
        boss_keys_repo = BossKeysRepository(session)
        boss_session_hub_repo = BossSessionHubRepository(session)

        if not fight_status:
            session_obj = await boss_session_repo.select_session(user_id)
            await boss_session_hub_repo.delete_hub(session_obj.hub_id)

            users_ids = await boss_session_repo.select_users_ids(user_id)
            for user_id in users_ids:
                last_fight_info = await user_repo.select_json(user_id, 'last_fight_info')
                last_fight_info['status'] = 102
                last_fight_info['info'] = {
                    'id': id,
                    'level': hub.level,
                    'time': hub.time.strftime('%H:%M:%S'),
                    'top': top,
                    'damage': session_obj.damage,
                    'type': hub.type,
                    'start_fight': hub.start_fight.strftime('%Y-%m-%d %H:%M:%S'),
                    'stop_fight': datetime.now().strftime('%Y-%m-%d %H:%M:%S')

                }
                await user_repo.update(user_id, {'last_fight_info': json.dumps(last_fight_info)})

            await session.commit()
            await websocket.close(reason='102')
            
            return  

        if message == 'QUIT':
            session_obj = await boss_session_repo.select_session(user_id)
            users_count = await boss_session_hub_repo.active_users(session_obj.hub_id)
            if (users_count - 1) <= 0:
                await boss_session_hub_repo.delete_hub(session_obj.hub_id)
            await boss_session_repo.delete_session(session_obj.id)

            last_fight_info = await user_repo.select_json(user_id, 'last_fight_info')
            last_fight_info['status'] = 101
            last_fight_info['info'] = {
                'id': id,
                'level': hub.level,
                'time': hub.time.strftime('%H:%M:%S'),
                'top': top,
                'damage': session_obj.damage,
                'type': hub.type,
                'start_fight': hub.start_fight.strftime('%Y-%m-%d %H:%M:%S'),
                'stop_fight': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            await user_repo.update(user_id, {'last_fight_info': json.dumps(last_fight_info)})

            await session.commit()
            await websocket.close(reason='101')

            return

        level = hub.level
        boss = await boss_repo.select_boss(id)
     
        users_ids = await boss_session_repo.select_users_ids(user_id)
        for user_id in users_ids:
            user_id = user_id[0]
            await boss_user_repo.update_boss_user(id, user_id, level)
            resources = {
                'authority': boss.authority,
                'cigarettes': boss.cigarettes,
                'knife': boss.knife,
                'sugar': boss.sugar,
                'makeshift': boss.makeshift,
                'poison': boss.poison,
                'toilet_paper': boss.toilet_paper,
                'rubles': boss.rubles
            }
            if level != 1:
                resources = {
                    'authority': getattr(boss, f'authority_{level}'),
                    'cigarettes': getattr(boss, f'cigarettes_{level}'),
                    'knife': getattr(boss, f'knife_{level}'),
                    'sugar': getattr(boss, f'sugar_{level}'),
                    'makeshift': getattr(boss, f'makeshift_{level}'),
                    'poison': getattr(boss, f'poison_{level}'),
                    'toilet_paper': getattr(boss, f'toilet_paper_{level}'),
                    'rubles': getattr(boss, f'rubles_{level}')
                }
            await resources_repo.update_recources(user_id, resources)

            boss = await boss_repo.select_boss(id)
            if boss.boss_id_key:
                next_boss = await boss_repo.select_boss(boss.boss_id_key)
                if next_boss and next_boss.keys != 0:
                    if not await boss_keys_repo.has_boss_keys(boss.boss_id_key, user_id):
                        await boss_keys_repo.setup_boss_keys(boss.boss_id_key, user_id, 1)
                    else:
                        await boss_keys_repo.get_keys(boss.boss_id_key, user_id)
            if level == 1 and boss.item_id:
                await users_items_repo.add_item(user_id, boss.item_id)
            elif level == 2 and boss.item_id_2:
                await users_items_repo.add_item(user_id, boss.item_id_2)
            elif level == 3 and boss.item_id_3:
                await users_items_repo.add_item(user_id, boss.item_id_3)

            session_obj = await boss_session_repo.select_session(user_id)
            await boss_session_repo.delete_session(session_obj.id)

            last_fight_info = await user_repo.select_json(user_id, 'last_fight_info')
            last_fight_info['status'] = 100
            last_fight_info['info'] = {
                'id': id,
                'level': hub.level,
                'time': hub.time.strftime('%H:%M:%S'),
                'top': top,
                'damage': session_obj.damage,
                'type': hub.type,
                'start_fight': hub.start_fight.strftime('%Y-%m-%d %H:%M:%S'),
                'stop_fight': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }

            zapret = await user_repo.get_zapret(user_id)
            zapret_type = zapret.zapret_type
            if zapret_type != 0:
                if zapret.take_zapret and (datetime.now() - zapret.take_zapret).total_seconds() // 3600 >= 1:
                    await user_repo.update_zapret(user_id)
                else:
                    resource = ''
                    match zapret_type:
                        case 1:
                            resource = 'knife'
                        case 2:
                            resource = 'makeshift'
                        case 3:
                            resource = 'poison'
                    await resources_repo.update_recources(user_id, {resource: 250})

            await user_repo.update(user_id, {'last_fight_info': json.dumps(last_fight_info)})

        await boss_session_hub_repo.delete_hub(hub.id)

        await session.commit()

    await websocket.close(reason='100')
