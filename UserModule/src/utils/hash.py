from hashlib import sha256
from typing import ( List, Any )

import config 


def compare_hash(hash: str, values: List[Any]) -> bool:
    string = ''.join(str(el) for el in values)
    return sha256((config.HASH_SALT + string).encode()).hexdigest() == hash
