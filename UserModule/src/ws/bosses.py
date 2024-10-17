import json
from random import randint
from datetime import ( datetime, timedelta )
import aiohttp

from sqlalchemy.ext.asyncio.session import AsyncSession

from fastapi import ( WebSocket, WebSocketException, status,
                      APIRouter, Depends )

from storage.db import get_session_maker, get_session
from services.boss import BossObserver
from utils.token import decode_token
from models.resources import Resources
import lib.vk as vk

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
from repositories.brigades import Brigades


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
    stage2 = stages[1]
    stage3 = stages[2]
    stage4 = stages[3]
    stage5 = stages[4]
    stage6 = stages[5]
    stage7 = stages[6]
    stage8 = stages[7]
    stage9 = stages[8]
    stage10 = stages[9]
    knife_damage += (stage9[5] + stage9[0] + stage6[8] + stage1[0] + stage1[8] + stage4[0] + stage4[5] +  stage6[0]) * 50 + (stage8[0] + stage7[0] + stage2[0] + stage3[0]) * 25 + (stage5[0] + stage10[0]) * 100
    makeshift_damage += (stage9[5] + stage9[0] + stage6[9] + stage1[1] + stage1[9] + stage4[0] + stage6[1] + stage4[5]) * 50 + (stage8[1] + stage7[1] + stage2[1] + stage3[1]) * 25 + (stage5[1] + stage10[1]) * 100
    poison_damage += (stage9[5] + stage9[0] + stage6[10] + stage1[2] + stage1[10] + stage6[2] + stage4[0] + stage4[5]) * 50 + (stage8[2] + stage7[2] + stage2[2] + stage3[2]) * 25 + (stage5[2] + stage10[2]) * 100

    items = await users_items_repo.get_inventory(user_id)
    for item in items:
        if item.amount == item.max_count:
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
        if (datetime.now() - skill).total_seconds() // 3600 >= 24:
            skills[f'skill_3'] = ''
            await user_repo.update(user_id, {'skills': json.dumps(skills)})
        else:
            poison_damage += 1000
            knife_damage += 1000
            makeshift_damage += 1000

    zapret = await user_repo.get_zapret(user_id)
    zapret_type = zapret.zapret_type
    if zapret_type != 0:
        if zapret.take_zapret and (datetime.now() - zapret.take_zapret).total_seconds() // 3600 >= 1:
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

async def get_info(user_id: int, boss_id: int, vk_token: str, session: AsyncSession, data: dict):
    repo = BossSessionRepository(session)
    user_repo = UserRepository(session)
    boss_session_hub = BossSessionHubRepository(session)
    resources_repo = ResourcesRepository(session)
    boss_repo = BossRepository(session)
    boss_user_repo = BossUserRepository(session)
    brigades_repo = Brigades(session)

    [knife_damage, makeshift_damage, poison_damage] = await calculate_damage(user_id, session)
    total_damage = await user_repo.select_user_info_for_boss(user_id)

    talants = await user_repo.select_talants(user_id)

    strength = await resources_repo.select_resources_by_user_id(user_id, Resources.strength)

    session = await repo.select_session(user_id)
    hub = await boss_session_hub.select_hub(session.hub_id)
    users_ids = []
    if hub.type == 'common':
        async with aiohttp.ClientSession() as client:
            endpoint = vk.VKEndpoint(client)
            frineds_ids = await endpoint.get_friend(vk_token)
            users_ids = frineds_ids['response']['items']
    elif hub.type == 'brigade':
        brigade_id, = await brigades_repo.get_brigade(user_id)
        members = await brigades_repo.get_members(brigade_id)
        users_ids =  list(x.user_id for x in members)
    users_ids.append(user_id)
    users = await repo.get_top_damage(users_ids)
    top = [{'damage': user.damage, 'id': user.id, 'image': user.image, 'first_name': user.first_name} for user in users]
    if session.past_damage:
        past_top = json.loads(session.past_damage)
        old_data_dict = {user['id']: user['damage'] for user in past_top}
        for user in top:
            if user['id'] in old_data_dict:
                user['damage'] -= old_data_dict[user['id']]
    talant_damage = total_damage
    total_talant_points = talants['total_talant_points']
    i = 0
    while talant_damage - int(5000 * (1.01 ** i+1)) > 0:
        talant_damage -= int(5000 * (1.01 ** i))
        i += 1
    if talant_damage - int(5000 * (1.01 ** i)) > 0:
        talant_damage -= int(5000 * (1.01 ** i))

    boss = await boss_repo.select_boss(hub.boss_id)

    cof = 3 * hub.level - 3 if hub.level > 1 else hub.level
    if hub.level == 4:
        cof = 1
    
    boss_user = await boss_user_repo.get_boss_user(hub.boss_id, user_id)
 
    response = {'id': user_id,
                'health': max(hub.health, 0),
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
                'time': boss_user.time.strftime('%H:%M:%S'),
                'start_time': boss_user.start_fight.strftime('%Y-%m-%d %H:%M:%S'),
                'need_damage': int(5000 * (1.01 ** total_talant_points))}
    
    return {'data': response}

def calculate_talant_points(damage, cur_points=0):
    new_points = 0
    while damage >= 5000 * (1.01 ** new_points):
        damage -= 5000 * (1.01 ** new_points)
        new_points += 1

        if cur_points < new_points:
            cur_points += 1
        
    return new_points, cur_points

async def get_damage(user_id: int, boss_id: int, vk_token: str, session: AsyncSession, data: dict):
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
    brigades_repo = Brigades(session)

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
                           stages[0][7],
                           stages[3][1],
                           stages[5][7],
                           stages[8][1]])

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
            if (datetime.now() - skill).total_seconds() // 3600 >= 24:
                skills[f'skill_1'] = ''
                damage *= 2
                await user_repo.update(user_id, {'skills': json.dumps(skills)})
            else:
                damage *= 4

    talants = await user_repo.select_talants(user_id)

    session_obj = await boss_session_repo.select_session(user_id)

    users_ids = []
    hub = await boss_session_hub_repo.select_hub(session_obj.hub_id)
    if hub.type != 4:
        if hub.type == 'common':
            async with aiohttp.ClientSession() as client:
                endpoint = vk.VKEndpoint(client)
                frineds_ids = await endpoint.get_friend(vk_token)
                users_ids = frineds_ids['response']['items']
        elif hub.type == 'brigade':
            brigade_id, = await brigades_repo.get_brigade(user_id)
            members = await brigades_repo.get_members(brigade_id)
            users_ids =  list(x.user_id for x in members)
    users_ids.append(user_id)

    await boss_session_hub_repo.get_damage(users_ids, damage)

    await boss_session_repo.update_damage(user_id, damage)
    await user_repo.update_total_damage(user_id, damage)

    total_damage = await user_repo.select_user_info_for_boss(user_id)

    past_talant_points = talants['total_talant_points']
    talants['total_talant_points'] = calculate_talant_points(total_damage, talants['total_talant_points'])[0]
    talants['talant_points'] += talants['total_talant_points'] - past_talant_points
    
    await user_repo.update(user_id, {'talants': json.dumps(talants)})

    return await get_info(user_id, boss_id, vk_token, session, data)
    
async def get_damage_by_kulak(user_id: int, boss_id: int, vk_token: str, session: AsyncSession, data: dict):
    session_repo = BossSessionRepository(session)
    resources_repo = ResourcesRepository(session)
    user_repo = UserRepository(session)
    brigades_repo = Brigades(session)
    boss_session_hub = BossSessionHubRepository(session)

    strength = await resources_repo.select_resources_by_user_id(user_id, Resources.strength)
    session_obj = await session_repo.select_session(user_id)
    hub = await boss_session_hub.select_hub(session_obj.hub_id)
    damage = min(hub.health, strength)
    users_ids = []
    if hub.type != 4:
        if hub.type == 'common':
            async with aiohttp.ClientSession() as client:
                endpoint = vk.VKEndpoint(client)
                frineds_ids = await endpoint.get_friend(vk_token)
                users_ids = frineds_ids['response']['items']
        elif hub.type == 'brigade':
            brigade_id, = await brigades_repo.get_brigade(user_id)
            members = await brigades_repo.get_members(brigade_id)
            users_ids =  list(x.user_id for x in members)
    users_ids.append(user_id)
    await boss_session_hub.get_damage(users_ids, damage)
    
    await resources_repo.update_recources(user_id, {'strength': -damage})

    await session_repo.update_damage(user_id, damage)
    await user_repo.update_total_damage(user_id, damage)

    return await get_info(user_id, boss_id, vk_token, session, data)

async def quit(user_id: int, boss_id: int, vk_token: str, session: AsyncSession, data: dict):
    resources_repo = ResourcesRepository(session)

    if not await resources_repo.has_enough_resources(user_id, {'soap': 25}):
        return {'error': 'user has not enough resource'}

    await resources_repo.update_recources(user_id, {'soap': -25})

    return {'message': 'QUIT'}

async def add_time(user_id: int, boss_id: int, vk_token: str, session: AsyncSession, data: dict):
    repo = ResourcesRepository(session)
    boss_user_repo = BossUserRepository(session)

    if not await repo.has_enough_resources(user_id, {'soap': 25}):
        return {'error': 'user has not enough resource'}

    await boss_user_repo.add_time(user_id, boss_id)

    await repo.update_recources(user_id, {'soap': -25})

    return await get_info(user_id, boss_id, vk_token, session, data)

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
    vk_token = payload['vk_token']

    boss_session_repo = BossSessionRepository(session)
    boss_session_hub_repo = BossSessionHubRepository(session)

    if not await boss_session_repo.has_session(user_id):
        raise WebSocketException(status.WS_1003_UNSUPPORTED_DATA)
    
    session_obj = await boss_session_repo.select_session(user_id)
    hub = await boss_session_hub_repo.select_hub(session_obj.hub_id)
    id = hub.boss_id

    await websocket.accept()

    observer = BossObserver(user_id, vk_token, id)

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
                boss_user = await boss_user_repo.get_boss_user(id, user_id)
                last_fight_info = await user_repo.select_json(user_id, 'last_fight_info')
                last_fight_info['status'] = 102
                last_fight_info['info'] = {
                    'id': id,
                    'level': hub.level,
                    'time': boss_user.time.strftime('%H:%M:%S'),
                    'top': top,
                    'damage': session_obj.damage,
                    'type': hub.type,
                    'start_fight': boss_user.start_fight.strftime('%Y-%m-%d %H:%M:%S'),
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
            boss_user = await boss_user_repo.get_boss_user(id, user_id)
            last_fight_info = await user_repo.select_json(user_id, 'last_fight_info')
            last_fight_info['status'] = 101
            last_fight_info['info'] = {
                'id': id,
                'level': hub.level,
                'time': boss_user.time.strftime('%H:%M:%S'),
                'top': top,
                'damage': session_obj.damage,
                'type': hub.type,
                'start_fight': boss_user.start_fight.strftime('%Y-%m-%d %H:%M:%S'),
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
            boss_user = await boss_user_repo.get_boss_user(id, user_id)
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
            elif level == 4 and boss.item_id_4:
                await users_items_repo.add_item(user_id, boss.item_id_4)

            session_obj = await boss_session_repo.select_session(user_id)
            await boss_session_repo.delete_session(session_obj.id)

            last_fight_info = await user_repo.select_json(user_id, 'last_fight_info')
            last_fight_info['status'] = 100
            last_fight_info['info'] = {
                'id': id,
                'level': hub.level,
                'time': boss_user.time.strftime('%H:%M:%S'),
                'top': top,
                'damage': session_obj.damage,
                'type': hub.type,
                'start_fight': boss_user.start_fight.strftime('%Y-%m-%d %H:%M:%S'),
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
