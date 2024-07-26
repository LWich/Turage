from datetime import ( datetime, timedelta )
from typing import ( Dict, Any )
from fastapi.responses import JSONResponse
from fastapi import status
import sqlalchemy as sa
from sqlalchemy.ext.asyncio.session import AsyncSession
import models.katala as katala_table
import random


DATE_FMT = "%Y-%m-%d"
(CARDS := [str(i) for i in range(2, 11)]).extend(["J", "Q", "K", "A"])
CHANGES = {0: 0, 5: 1, 10: 2, 30: 3, 50: 4, 70: 5, 80: 6, 90: 7}
SUITS = ["H", "S", "D", "C"]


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
        await self.session.execute(stmt)
    
    async def update_last_jackpot(self, user_id: int):
        stmt = sa.update(katala_table.Katala).values({
            'last_take_jackpot': datetime.now()
        }).where(katala_table.Katala.user_id == user_id)
        await self.session.execute(stmt)
    
    async def select_user_id_last_jackpot(self):
        tablename = katala_table.Katala.__tablename__
        stmt = sa.text('SELECT user_id FROM {0} ORDER BY last_take_jackpot DESC LIMIT 1'.format(tablename))
        rows = await self.session.execute(stmt)
        user_id = rows.first()
        if not user_id:
            return None 
        return user_id[0]
    
    async def setup_table(self, user_id: int):
        tablename = katala_table.Katala.__tablename__
        stmt = sa.text('''INSERT INTO {0} (user_id, in_process)
                       VALUES ({1}, FALSE)'''.format(
                           tablename, user_id))
        await self.session.execute(stmt)
    
    async def check_table(self, user_id: int):
        tablename = katala_table.Katala.__tablename__
        stmt = sa.text('''SELECT in_process, last_game, level FROM {0} WHERE user_id={1}'''.format(tablename, user_id))
        res = await self.session.execute(stmt)
        if (m := res.first()) is None:
            return False, None, None, None
        in_process, last_game, level = m
        return True, in_process, last_game, level
    
    async def start_game(self, user_id: int, level: int) -> tuple[bool, Dict]:
        cards = await self.take_cards(user_id)
        changes = max(list(CHANGES[x] for x in CHANGES.keys() if x <= level))
        await self.set_characteristic(user_id, changes=changes, in_process="TRUE")
        return {"cards": cards, "changes": changes}
    
    async def stop_game(self, user_id) -> int:
        res = await self.get_characteristic(user_id, "games", "level")
        games, level = res
        games += 1
        if games % 20 == 0:
            level += 1
        await self.set_characteristic(user_id, games=games, level=level, in_process="FALSE")
        
    async def take_cards(self, user_id: int):
        cards = list()
        while len(cards) != 2:
            if x := (random.choice(CARDS) + random.choice(SUITS)):
                cards.append(x)
        cards = ",".join(cards)
        await self.set_characteristic(user_id, cards=f"'{cards}'")
        return cards

    async def pick_new(self, user_id: int, num: int) -> tuple[int, str]:
        result = await self.get_characteristic(user_id, "cards", "in_process", "changes")
        if result is None:
            return {"error": "game wasn't started", "code": status.HTTP_400_BAD_REQUEST}
        cards, in_progress, changes = result
        if not in_progress:
            return {"error": "game wasn't started", "code": status.HTTP_400_BAD_REQUEST}
        if changes == 0:
            return {"error": "no changes left", "code": status.HTTP_400_BAD_REQUEST}
        cards = cards.split(',')
        while (new_card := (random.choice(CARDS) + random.choice(SUITS))) in cards:
            continue
        cards[num] = new_card
        await self.set_characteristic(user_id, cards=f"'{','.join(cards)}'", changes=changes-1)
        return {"cards": f"{','.join(cards)}", "code": status.HTTP_200_OK}
