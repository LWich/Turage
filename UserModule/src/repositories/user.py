import json
from typing import List, Dict
from datetime import datetime

import sqlalchemy as sa
from sqlalchemy.ext.asyncio.session import AsyncSession

import models.user as user
import models.users_and_items as items
import models.resources as resources


class UserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session: AsyncSession = session

    async def insert_user(self,
                          id: int, 
                          first_name: str, 
                          last_name: str,
                          image: str) -> None:
        tablename = user.User.__tablename__
        stmt = sa.text('''
        INSERT INTO {0} (id, first_name, last_name, image) 
        SELECT {1}, \'{2}\', \'{3}\', \'{4}\' WHERE NOT EXISTS (SELECT 1 
        FROM {0} WHERE id={1})
        '''.format(tablename, id, first_name, last_name, image))
        await self.session.execute(stmt)
    
    async def update_damage(self, id: int, damage: int, type: str=None):
        tablename = user.User.__tablename__
        if not type:
            stmt = sa.text('''
            UPDATE {0} SET poison_damage=poison_damage+{1}, knife_damage=knife_damage+{1}, makeshift_damage=makeshift_damage+{1}
            WHERE id={2}
            '''.format(tablename, damage, id))
        else:
            stmt = sa.text('''
            UPDATE {0} SET {3}_damage=poison_damage+{1}
            WHERE id={2}
            '''.format(tablename, damage, id, type))
        await self.session.execute(stmt)

    async def update_yard(self, id: int):
        stmt = sa.update(user.User).values({
            'yard_rewards': datetime.today()
        }).where(user.User.id == id)
        await self.session.execute(stmt)

    async def update_energy(self, id: int, energy: int):
        tablename = user.User.__tablename__
        stmt = sa.text('''
        UPDATE {0} SET total_spend_energy=total_spend_energy+{1}
        WHERE id={2}
        '''.format(tablename, energy, id))
        await self.session.execute(stmt)

    async def insert_user_items(self, user_id: int):
        stmt = sa.insert(items.users_and_items).values({'user_id': user_id})
        await self.session.execute(stmt)

    async def select_rating(self, limit: int):
        user_tablename = user.User.__tablename__
        resources_tablename = resources.Resources.__tablename__
        stmt = sa.text('''
        SELECT {0}.id, {0}.image, {1}.authority 
        FROM {0} JOIN {1} ON {0}.id = {1}.user_id 
        ORDER BY {1}.authority DESC 
        LIMIT {2}
        '''.format(user_tablename, resources_tablename, limit))
        rows = await self.session.execute(stmt)
        return rows

    async def select_energy(self, limit: int):
        user_tablename = user.User.__tablename__
        stmt = sa.text('''
        SELECT id, image, total_spend_energy FROM {0}
        ORDER BY total_spend_energy DESC 
        LIMIT {1}
        '''.format(user_tablename, limit))
        rows = await self.session.execute(stmt)
        return rows
    
    async def select_damage(self, limit: int):
        tablename = user.User.__tablename__
        stmt = sa.text('''
        SELECT id, image, total_damage FROM {0}
        ORDER BY total_damage DESC 
        LIMIT {1}
        '''.format(tablename, limit))
        rows = await self.session.execute(stmt)
        return rows

    async def select_friends_rating(self, limit: int, ids: List[int]):
        users_tablename = user.User.__tablename__
        resources_tablename = resources.Resources.__tablename__
        stmt = sa.text('''
        SELECT {0}.id, {0}.image, {1}.authority FROM {0} 
        JOIN {1} ON {1}.user_id={0}.id
        WHERE {0}.id IN ({2}) LIMIT {3} 
        '''.format(users_tablename, resources_tablename,
                   ', '.join(str(id) for id in ids), limit))
        rows = await self.session.execute(stmt)
        return rows
    
    async def update_resourses(self, user_id: int, resourses: Dict[str, int]):
        tablename = resources.Resources.__tablename__
        whereclause = ','.join(f'{resourse}={resourse}+{value}' for resourse, value in resourses.items())
        stmt = sa.text('''
        UPDATE {0}
        SET {1}
        WHERE user_id={2}
        '''.format(tablename, whereclause, user_id))
        await self.session.execute(stmt)
    
    async def select_items(self, user_id: int):
        tablename = items.users_and_items.__tablename__
        stmt = sa.text('''
        SELECT *
        FROM {0}
        WHERE user_id={1}
        '''.format(tablename, user_id))
        rows = await self.session.execute(stmt)
        return rows

    async def select_image(self, user_id: int):
        tablename = user.User.__tablename__
        stmt = sa.text('''
        SELECT image
        FROM {0}
        WHERE id={1}
        '''.format(tablename, user_id))
        rows = await self.session.execute(stmt)
        return rows.first()[0]
    
    async def is_exists(self, user_id: int) -> bool:
        tablename = user.User.__tablename__
        stmt = sa.text('''
        SELECT EXISTS (SELECT 1 FROM {0} WHERE id={1})
        '''.format(tablename, user_id))
        rows = await self.session.execute(stmt)
        return rows.first()[0]

    async def select_user_by_id(self, user_id: int):
        user_tablename = user.User.__tablename__
        resources_tablename = resources.Resources.__tablename__
        stmt = sa.text('''
        SELECT {0}.yard_rewards, {0}.take_crow, {1}.krisha, {0}.interaction, {0}.first_name, {0}.last_name, {0}.image, {1}.cigarettes, {1}.energy, 
        {1}.poison, {1}.makeshift, {1}.knife, {1}.strength, {1}.authority, 
        {1}.rubles, {1}.sugar, {1}.match, {1}.condensed_milk, {1}.soap, {1}.toilet_paper, 
        {1}.tickets, {1}.chips FROM {0} JOIN {1} ON {0}.id = {1}.user_id 
        WHERE {0}.id = {2}
        '''.format(user_tablename, resources_tablename, user_id))
        rows = await self.session.execute(stmt)  
        return rows.first()   

    async def update_user(self, id: int, first_name: str, last_name: str):
        data = {}
        if first_name:
            data['first_name'] = first_name
        if last_name:
            data['last_name'] = last_name

        stmt = sa.update(user.User).values(data).where(user.User.id == id)

        await self.session.execute(stmt)
    
    async def get_zapret(self, id: int):
        today = datetime.today()
        stmt = sa.update(user.User).values({
            'has_zapret': True,
            'take_zapret': today.date()
        }).where(user.User.id == id)
        await self.session.execute(stmt)

    async def has_zapret(self, id: int) -> bool:
        stmt = sa.select(user.User.has_zapret).where(user.User.id == id)
        rows = await self.session.execute(stmt)
        return rows.first()[0]
    
    async def set_zapret_type(self, id: int, type: int):
        stmt = sa.update(user.User).values({
            'zapret_type': type,
            'has_zapret': False
        }).where(user.User.id == id)
        await self.session.execute(stmt)
    
    async def get_zapret_type(self, id: int):
        stmt = sa.select(user.User.zapret_type).where(user.User.id == id)
        rows = await self.session.execute(stmt)
        return rows.first()[0]

    async def select_damage_by_user_id(self, user_id: int):
        stmt = sa.select(user.User.knife_damage, user.User.makeshift_damage, user.User.poison_damage).where(user.User.id == user_id)
        rows = await self.session.execute(stmt)
        return rows.first()
    
    async def select_user_info_for_boss(self, user_id: int):
        tablename = user.User.__tablename__
        stmt = sa.text('''
        SELECT total_damage FROM {0} WHERE id={1}
        '''.format(tablename, user_id))
        rows = await self.session.execute(stmt)
        return rows.first()[0]
    
    async def update_total_damage(self, user_id: int, damage: int):
        tablename = user.User.__tablename__
        stmt = sa.text('''
        UPDATE {0}
        SET total_damage=total_damage+{1}
        WHERE id={2}
        '''.format(tablename, damage, user_id))
        await self.session.execute(stmt)
        
    async def select_quest(self, id: int):
        stmt = sa.select(user.User.quest).where(user.User.id == id)
        rows = await self.session.execute(stmt)
        quest = rows.first()[0]
        return json.loads(quest)

    async def update_quest_amount(self, id: int):
        quest = await self.select_quest(id)
        quest['amount'] += 1
        stmt = sa.update(user.User).values({
            'quest': json.dumps(quest)
        }).where(user.User.id == id)
        await self.session.execute(stmt)
        return quest['amount']
    
    async def update_total_amount(self, id: int):
        quest = await self.select_quest(id)

        today = datetime.today()

        quest['total'] += 1
        quest['completed_days'].append(today.day)

        stmt = sa.update(user.User).values({
            'quest': json.dumps(quest)
        }).where(user.User.id == id)
        await self.session.execute(stmt)

    async def select_bosses(self, id: int):
        stmt = sa.select(user.User.bosses).where(user.User.id == id)
        rows = await self.session.execute(stmt)
        quest = rows.first()[0]
        return json.loads(quest)

    async def update_bosses(self, id: int, bosses: dict):
        bosses = json.dumps(bosses)
        stmt = sa.update(user.User).values({'bosses': bosses}).where(user.User.id == id)
        await self.session.execute(stmt)
    
    async def update_quest(self, id: int, quest: dict):
        quest = json.dumps(quest)
        stmt = sa.update(user.User).values({'quest': quest}).where(user.User.id == id)
        await self.session.execute(stmt)
        
    async def select_talants(self, id: int):
        stmt = sa.select(user.User.talants).where(user.User.id == id)
        rows = await self.session.execute(stmt)
        quest = rows.first()[0]
        return json.loads(quest)

    async def update_talants(self, id: int, talants: dict):
        talants = json.dumps(talants)
        stmt = sa.update(user.User).values({'talants': talants}).where(user.User.id == id)
        await self.session.execute(stmt)

    async def select_interaction(self, id: int):
        stmt = sa.select(user.User.interaction).where(user.User.id == id)
        rows = await self.session.execute(stmt)
        interaction = rows.first()[0]
        return json.loads(interaction)

    async def update_interaction(self, id: int, interaction: dict):
        interaction = json.dumps(interaction)
        stmt = sa.update(user.User).values({'interaction': interaction}).where(user.User.id == id)
        await self.session.execute(stmt)

    async def select_krisha(self, id: int):
        stmt = sa.select(user.User.krisha).where(user.User.id == id)
        rows = await self.session.execute(stmt)
        krisha = rows.first()[0]
        return json.loads(krisha)

    async def update_krisha(self, id: int, krisha: dict):
        krisha = json.dumps(krisha)
        stmt = sa.update(user.User).values({'krisha': krisha}).where(user.User.id == id)
        await self.session.execute(stmt)
    
    async def take_crow(self, id: int):
        stmt = sa.update(user.User).values({'take_crow': datetime.today()}).where(user.User.id == id)
        await self.session.execute(stmt)
        