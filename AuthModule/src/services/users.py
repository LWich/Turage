import aiohttp
from typing import Union

import config


class UsersService:
    def __init__(self, session: aiohttp.ClientSession) -> None:
        self.session: aiohttp.ClientSession = session 
    
    async def create_user(self, 
                          id: int, 
                          first_name: str, 
                          last_name: str, 
                          image: str) -> Union[int, str]:
        json = {
            'id': id,
            'first_name': first_name,
            'last_name': last_name,
            'image': image 
        }
        async with self.session.post(config.USER_SERVICE, json=json) as response:
            return response.status, await response.json()
