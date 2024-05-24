from datetime import ( datetime, timedelta )
from typing import List, Dict, Any

import sqlalchemy as sa
from sqlalchemy.ext.asyncio.session import AsyncSession
import models.katala as katala_table
import repositories.resources as resources_repository
import repositories.users_and_items as items_repository
import random
import itertools

(CARDS := [str(i) for i in range(2, 11)]).extend(["J", "Q", "K", "A"])
CHANGES = {0: 0, 5: 1, 10: 2, 30: 3, 50: 4, 70: 5, 80: 6, 90: 7}
PRIZES = {"A,A": {"authority": 10000}, "K,K": {"authority": 7000},
          "Q,Q": {"authority": 5000}, "J,J": {"tickets": 1},
          "10,10": {"poison": 500}, "7,7": {"authority": 500},
          "default": {"authority": 50}}
HAT_ID = ...

class KatalaRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session: AsyncSession = session
    
    async def get_characteristic(self, user_id: int, *characteristics: tuple[str]) -> int:
        tablename = katala_table.Katala.__tablename__
        stmt = sa.text("""SELECT {2} FROM {0} WHERE user_id={1};""".format(tablename, user_id, ", ".join(characteristics)))
        res = await self.session.execute(stmt)
        return res.first()
    
    async def set_characteristic(self, user_id: int, **characteristics: dict[str, Any]) -> int:
        tablename = katala_table.Katala.__tablename__
        stmt = sa.text("""UPDATE {0} SET {1} WHERE user_id={2};""".format(tablename,
                                                                 ", ".join(f"{attr}={val}" for attr, val in characteristics.items()),
                                                                  user_id))
        res = await self.session.execute(stmt)
    
    async def setup_table(self, user_id: int):
        tablename = katala_table.Katala.__tablename__
        stmt = sa.text('''INSERT INTO {0} (user_id, in_process, last_game)
                       VALUES ({1}, FALSE, '{2}')'''.format(
                           tablename, user_id, 
                           cur_time := datetime.now().strftime("%d-%m-%Y %H-%M-%S")))
        await self.session.execute(stmt)
        return cur_time

    async def level_up(self, user_id: int):
        tablename = katala_table.Katala.__tablename__
        stmt = sa.text("""UPDATE {0} SET level=level+1""".format(tablename))
        await self.session.execute(stmt)

    async def add_game(self, user_id: int):
        tablename = katala_table.Katala.__tablename__
        stmt = sa.text("""UPDATE {0} SET games=games+1""".format(tablename))
        await self.session.execute(stmt)
    
    async def start_game(self, user_id: int) -> tuple[bool, Dict]:
        tablename = katala_table.Katala.__tablename__
        stmt = sa.text('''SELECT in_process, level, free, last_game 
                       FROM {0} WHERE user_id={1}'''.format(tablename, user_id))
        res = await self.session.execute(stmt)
        res = res.first()
        created = None
        if res is None:
            created = await self.setup_table(user_id)
            in_process, level, free, last_game = False, 1, True, None
        else:
            in_process, level, free, last_game = res
        if in_process:
            return False, None
        if last_game is not None and \
                                datetime.strptime(last_game, "%d-%m-%Y %H-%M-%S") \
                                <= datetime.now()-timedelta(days=1):
            free = True
        if not free:
            resources_repo = resources_repository.ResourcesRepository(self.session)
            energy = await resources_repo.has_enough_resources(user_id, {"energy": 50})
            if not energy:
                return False, None
            await resources_repo.update_recources(user_id, {"energy": -50})
        in_process, last_game = True, datetime.now().strftime("%d-%m-%Y %H-%M-%S")
        cards = await self.take_cards(user_id)
        changes = max(list(CHANGES[x] for x in CHANGES.keys() if x <= level))
        await self.set_characteristic(user_id, changes=changes, free="FALSE", in_process="TRUE", last_game=f"'{last_game}'")
        return True, {"cards": cards, "changes": changes}
    
    async def stop_game(self, user_id) -> int:
        res = await self.get_characteristic(user_id, "in_process", "games", "level", "cards")
        if res is None:
            return 1
        in_process, games, level, cards = res
        if not in_process:
            return 1
        resources_repo = resources_repository.ResourcesRepository(self.session)
        items_repo = items_repository.UsersItemsRepository(self.session)
        match cards:
            case "A,A":
                await resources_repo.update_recources(user_id, PRIZES["A,A"])
                await items_repo.add_item(user_id, ...)
            case "K,K":
                await resources_repo.update_recources(user_id, PRIZES["K,K"])
                await items_repo.add_item(user_id, ...)
            case "Q,Q":
                await resources_repo.update_recources(user_id, PRIZES["Q,Q"])
                await items_repo.add_item(user_id, ...)
            case "J,J"|"10,10"|"9,9"|"8,8"|"7,7" as combo:
                await resources_repo.update_recources(user_id, PRIZES[combo])
            case _:
                await resources_repo.update_recources(user_id, PRIZES["default"])
        games += 1
        if games % 20 == 0:
            level += 1
        await self.set_characteristic(user_id, games=games, level=level, in_process="FALSE")
        return 200
        

    async def take_cards(self, user_id: int):
        await self.set_characteristic(user_id, cards=f"'{(first := random.choice(CARDS))},{(second := random.choice(CARDS))}'")
        return f"{first},{second}"

    async def pick_new(self, user_id: int, num: int) -> tuple[int, str]:
        result = await self.get_characteristic(user_id, "cards", "in_process", "changes")
        if result is None:
            return 0, None
        cards, in_progress, changes = result
        if not in_progress:
            return 0, None
        if changes == 0:
            return 1, None
        cards = cards.split(',')
        cards[num] = random.choice(CARDS)
        await self.set_characteristic(user_id, cards=f"'{cards[0]},{cards[1]}'", changes=changes-1)
        return 200, {"cards": f"'{cards[0]},{cards[1]}'"}