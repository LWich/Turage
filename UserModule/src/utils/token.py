import jwt
import config


def decode_token(token: str) -> dict:
    return jwt.decode(token, config.SECRET_KEY, algorithms = 'HS256')
