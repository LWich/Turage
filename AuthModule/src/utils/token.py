from datetime import ( datetime, timedelta, timezone )
from uuid import uuid1
from typing import Union

import jwt
import config

import utils.exceptions


def encode_token(user_id: int, vk_token: str) -> str:
    payload = {
        'exp': datetime.now(tz=timezone.utc) + config.TOKEN_EXPIRE_IN,
        'vk_token': vk_token,
        'user_id': user_id
    }
    return jwt.encode(payload, config.SECRET_KEY)


def decode_token(token: str) -> dict:
    return jwt.decode(token, config.SECRET_KEY, algorithms = 'HS256')


def get_refresh_token() -> str:
    return uuid1().hex


def get_token_pair(user_id: int, access_token: str) -> Union[str, str]:
    access_token = encode_token(user_id, access_token)
    refresh_token = get_refresh_token()
    return [access_token, refresh_token]


async def check_refresh_token(refresh_token: str, past_refresh_token: str, expires_in: int) -> None:
    if past_refresh_token != refresh_token:
        raise utils.exceptions.IncorrectRefreshToken

