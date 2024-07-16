from datetime import ( datetime, timedelta, timezone )

import jwt



def encode_token(user_id: int, vk_token: str) -> str:
    payload = {
        'exp': datetime.now(tz=timezone.utc) + timedelta(hours=1000),
        'vk_token': vk_token,
        'user_id': user_id
    }
    return jwt.encode(payload, '9b764b43b19b9150cb1c32a2d8eac039b7daf25bd4d6b858ea9a3a0afc31f28d')

print(encode_token(223851324, 'vk1.a.mANKUXqmKnu5iJf0ZkQWFge7Ulfw7wzmF3UKdFDXfe1MvIDGTq0iRfNEcwRzjPye5goUe1fOy4kWxoPbqCYGUb4F8aA8VZ74pV3AVnoZF0zGuFzuuZQkLDZcCEMmCSJyvsN_qSZ1Yq3c8mBalhL4fXHlRu5gTYpoMjbDBVW8f9oP7AtLEUlE4mDoz2_3yUbCyDyAszrGNyLrL8tcZ-IZwA'))

