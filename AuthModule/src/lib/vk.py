from typing import Any

import aiohttp

import config 


class VKEndpoint:
    def __init__(self, session: aiohttp.ClientSession) -> None:
        self.session: aiohttp.ClientSession = session
    
    async def get_profile_info(self, access_token: str) -> dict[str, Any]:
        url = config.VK_API_ENDPOINT + '/method/account.getProfileInfo?access_token={0}&v={1}' \
            .format(access_token, config.API_VERSION)
        async with self.session.get(url) as response:
            return await response.json()

    async def get_access_token(self, code: str) -> dict[str, Any]:
        url = config.VK_OAUTH_ENDPOINT + '/access_token?client_id={0}&client_secret={1}&code={2}&redirect_uri={3}&v={4}&scope={5}' \
            .format(config.CLIENT_ID, config.CLIENT_SECRET, code, config.REDIRECT_URL, config.API_VERSION, config.SCOPE)
        async with self.session.get(url) as response:
            return await response.json()
        