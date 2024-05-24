import jwt
import config


def encode_token(user_id: int) -> str:
    payload = {
        'user_id': user_id
    }
    return jwt.encode(payload, config.SECRET_KEY)


def decode_token(token: str) -> dict:
    return jwt.decode(token, config.SECRET_KEY, algorithms = 'HS256')
