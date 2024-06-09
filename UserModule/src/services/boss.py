from sqlalchemy.ext.asyncio.session import AsyncSession


class BossObserver:
    def __init__(self, user_id: int, boss_id: int, session: AsyncSession) -> None:
        self.user_id = user_id
        self.boss_id = boss_id

        self.session = session

        self.command_pool = {}
        
    def add_command(self, command_name: str, func):
        self.command_pool[command_name] = func
    
    async def route_command(self, command_name: str, data: dict):
        res = await self.command_pool[command_name](self.user_id, self.boss_id, self.session, data)
        return res
