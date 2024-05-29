from typing import Any

import aiohttp

import config 


class VKEndpoint:
    def __init__(self, session: aiohttp.ClientSession) -> None:
        self.session: aiohttp.ClientSession = session
    
    # TODO add cache to friends
    async def get_friend(self, access_token: str):
        url = config.VK_API_ENDPOINT + '/method/friends.get?access_token={0}&v={1}' \
            .format(access_token, config.API_VERSION)
        async with self.session.get(url.__str__()) as response:
            return await response.json()
        