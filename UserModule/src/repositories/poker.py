from datetime import ( datetime, timedelta )
from typing import List, Dict, Any

import sqlalchemy as sa
from sqlalchemy.ext.asyncio.session import AsyncSession
import models.poker as poker_table
import repositories.users_and_items as items_repository
import random
import itertools

(CARDS := [str(i) for i in range(2, 11)]).extend(["J", "Q", "K", "A"])
CHANGES = {0: 0, 5: 1, 50: 2, 100: 3}
PRIZES = {"A,A": {"authority": 10000}, "K,K": {"authority": 7000},
          "Q,Q": {"authority": 5000}, "J,J": {"tickets": 1},
          "10,10": {"poison": 500}, "7,7": {"authority": 500},
          "default": {"authority": 50}}
SUITS = ["H", "S", "D", "C"]
DATE_FMT = "%Y-%m-%d"

class PokerRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session: AsyncSession = session

    async def update_combination(self, user_id: int, combimation: int):
        stmt = sa.update(poker_table.Poker).values({
            'combination': combimation, 
            'last_take_combination': datetime.now()
        }).where(poker_table.Poker.user_id == user_id)
        await self.session.execute(stmt)

    async def last_best_combination(self):
        tablename = poker_table.Poker.__tablename__
        stmt = sa.text('SELECT user_id FROM {0} WHERE combination != 0 ORDER BY combination DESC, last_take_combination DESC'.format(tablename))
        rows = await self.session.execute(stmt)
        row = rows.first()
        if not row:
            return None 
        return row[0]
    
    async def get_characteristic(self, user_id: int, *characteristics: tuple[str]) -> int:
        tablename = poker_table.Poker.__tablename__
        stmt = sa.text("""SELECT {2} FROM {0} WHERE user_id={1};""".format(tablename, user_id, ", ".join(characteristics)))
        res = await self.session.execute(stmt)
        return res.first()
    
    async def set_characteristic(self, user_id: int, **characteristics: dict[str, Any]) -> int:
        tablename = poker_table.Poker.__tablename__
        stmt = sa.text("""UPDATE {0} SET {1} WHERE user_id={2};""".format(tablename,
                                                                 ", ".join(f"{attr}={val}" for attr, val in characteristics.items()),
                                                                  user_id))
        res = await self.session.execute(stmt)
    
    async def check_table(self, user_id: int):
        tablename = poker_table.Poker.__tablename__
        stmt = sa.text('''SELECT in_process, games_today, current_day, level FROM {0} WHERE user_id={1}'''.format(tablename, user_id))
        res = await self.session.execute(stmt)
        if (m := res.first()) is None:
            return False, None, None, None, None
        in_process, games_today, current_day, level = m
        return True, in_process, games_today, current_day, level

    async def setup_table(self, user_id: int):
        tablename = poker_table.Poker.__tablename__
        stmt = sa.text('''INSERT INTO {0} (user_id, in_process, games_today, current_day)
                       VALUES ({1}, FALSE, 0, '{2}')'''.format(
                           tablename, user_id, 
                           cur_time := datetime.now().strftime("%d-%m-%Y")))
        await self.session.execute(stmt)
        return cur_time
    
    async def start_game(self, user_id: int, level: int) -> tuple[bool, Dict]:
        cards = await self.take_cards(user_id)
        changes = max(list(CHANGES[x] for x in CHANGES.keys() if x <= level))
        await self.set_characteristic(user_id, changes=changes, in_process="TRUE")
        return {"cards": cards, "changes": changes}
    
    async def stop_game(self, user_id) -> int:
        res = await self.get_characteristic(user_id, "games_total", "level")
        games_total, level= res
        games_total += 1
        if games_total % 20 == 0:
            level += 1
        await self.set_characteristic(user_id, games_total=games_total, level=level, in_process="FALSE")

    async def take_cards(self, user_id: int):
        cards = list()
        while len(cards) != 5:
            x = random.choice(CARDS) + random.choice(SUITS)
            if x not in cards:
                cards.append(x)
        cards = ",".join(cards)
        await self.set_characteristic(user_id, cards=f"'{cards}'")
        return cards

    async def pick_new(self, user_id: int, num: int) -> tuple[int, str]:
        result = await self.get_characteristic(user_id, "cards", "in_process", "changes")
        if result is None:
            return {"error": "game wasn't started"}
        cards, in_progress, changes = result
        if not in_progress:
            return {"error": "game wasn't started"}
        if changes == 0:
            return {"error": "no changes left"}
        cards = cards.split(',')
        while (new_card := (random.choice(CARDS) + random.choice(SUITS))) in cards:
            continue
        cards[num] = new_card
        await self.set_characteristic(user_id, cards=f"'{','.join(cards)}'", changes=changes-1)
        return {"cards": f"{','.join(cards)}"}