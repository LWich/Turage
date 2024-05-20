import aiohttp 
from typing import AsyncGenerator, Any

from fastapi import ( Depends, Request )
from fastapi.security import HTTPBearer

from jwt import PyJWTError

import utils.token
import utils.exceptions


async def client_session() -> AsyncGenerator[Any, aiohttp.ClientSession]:
    async with aiohttp.ClientSession() as session:
        yield session 

async def get_payload(request: Request):
    try:
        access_token = request.cookies.get('access_token')
        if not access_token:
            raise PyJWTError
        payload = utils.token.decode_token(access_token)
        return payload
    except PyJWTError:
        raise utils.exceptions.IncorrectCredits