import random 
from typing import Union

import config


def get_random_card(ids: list[int]) -> None | tuple[int, int]:
    if random.random() < config.CARD_CHANCE:
        category_id = (random.choice(ids)).decode("utf-8")
        card_id = random.randint(1, 7)
        return (category_id, card_id)
    return None 
