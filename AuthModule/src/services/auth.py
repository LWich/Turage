from typing import Union
from datetime import datetime

from sqlalchemy.ext.asyncio.session import AsyncSession

import config
import utils.token as token
import storage.repository as repository


class AuthService:
    def __init__(self, session: AsyncSession) -> None:
        self.session: AsyncSession = session 
        self.repo: repository.SQLAlchemyRepository = repository.SQLAlchemyRepository(self.session)
    
    async def save_tokens(self, user_id: int, access_token: str) -> Union[str, str, float]:
        [access_token, refresh_token] = token.get_token_pair(user_id, access_token)
        expires_in = (datetime.today() + config.REFRESH_TOKEN_EXPIRE_IN).timestamp()
        await self.repo.insert_session(user_id, refresh_token, expires_in)
        return access_token, refresh_token, expires_in

    async def update_refresh_token(self, 
                                   user_id: int, 
                                   refresh_token: str,
                                   expires_in: float) -> None:
        await self.repo.update_refresh_token(user_id, refresh_token, expires_in)

    async def update_tokens_pair(self, 
                                 user_id: int,
                                 refresh_token: str,
                                 vk_token: str) -> Union[str, str, float]:
        data = await self.repo.get_refresh_token_by_user_id(user_id)
        await token.check_refresh_token(refresh_token, 
                                        data.refresh_token,
                                        data.expires_in)
        expires_in = (datetime.today() + config.REFRESH_TOKEN_EXPIRE_IN).timestamp()
        [access_token, new_refresh_token] = token.get_token_pair(user_id, vk_token)
        await self.update_refresh_token(user_id, new_refresh_token, expires_in)
        return [access_token, new_refresh_token, expires_in]
    