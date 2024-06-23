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
