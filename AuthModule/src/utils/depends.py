import aiohttp 
from typing import AsyncGenerator, Any
from datetime import ( datetime, timezone )

from fastapi import Request

from jwt import PyJWTError

import utils.token
import utils.exceptions


async def client_session() -> AsyncGenerator[Any, aiohttp.ClientSession]:
    async with aiohttp.ClientSession() as session:
        yield session 


def get_payload(request: Request):
    try:
        access_token = request.cookies.get('access_token')
        if not access_token:
            raise PyJWTError
        payload = utils.token.decode_token(access_token)
        expires = datetime.fromtimestamp(payload['exp'])
        if (expires.replace(tzinfo=timezone.utc) - datetime.now(tz=timezone.utc)).total_seconds() < 0:
            raise utils.exceptions.TokenIsExpired
        return payload
    except PyJWTError:
        raise utils.exceptions.IncorrectCredits


def get_refresh_token(request: Request):
    refresh_token = request.cookies.get('refresh_token')
    if not refresh_token:
        raise utils.exceptions.MissRefreshToken
    return refresh_token
