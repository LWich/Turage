from random import ( choice, randint )


def get_random_rewards():
    value = -1
    ch = choice(['limit', 'soap', 'damage', 'common'])
    match ch:
        case 'soap':
            value = randint(150, 250)
        case 'damage':
            value = randint(700, 1000)
    return ch, value 


def get_rewards_from_boxes(id: int):
    chance = randint(1, 100)
    if chance == 1 and id == 1:
        return 'crow', -1
    elif chance < 15 and id <= 2:
        return 'soap', 50
    
    value = 1
    ch = choice(['damage', 'cigarettes', 'sugar', 'toilet_paper', 'condensed_milk', 'set'])
    match ch:
        case 'damage':
            value = randint(150, 200)
        case 'cigarettes':
            value = randint(1000, 1500)
        case 'sugar':
            value = randint(1000, 1500)
        case 'toilet_paper':
            value = randint(20 ,50)
        case 'condensed_milk':
            value = randint(20, 50)
    return ch, value