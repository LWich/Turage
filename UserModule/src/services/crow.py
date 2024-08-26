from random import ( choice, randint, uniform )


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
    rewards = [
        {'name': 'crow', 'chance': 1, 'amount': -1},
        {'name': 'soap','chance': 0.1, 'amount': 50},
        {'name': 'cigarettes', 'chance': 19.78, 'amount': randint(1000, 1500)},
        {'name': 'damage', 'chance': 19.78, 'amount': randint(150, 200)},
        {'name': 'sugar', 'chance': 19.78, 'amount': randint(1000, 1500)},
        {'name': 'toilet_paper', 'chance': 19.78, 'amount': randint(20 ,50)},
        {'name': 'condensed_milk', 'chance': 19.78, 'amount': randint(20 ,50)}
    ]

    if id == 1:
        rewards = rewards[2:]
        for reward in rewards:
            reward['chance'] += 0.22 
    elif id == 2:
        rewards = rewards[1:]
        for reward in rewards:
            reward['chance'] += 0.17

    total_chance = sum(reward['chance'] for reward in rewards)

    rand = uniform(0, total_chance)

    current_sum = 0
    for reward in rewards:
        current_sum += reward['chance']
        if rand <= current_sum:
            return reward['name'], reward['amount']
