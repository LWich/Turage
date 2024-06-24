import random


def get_reward():
    rewards = [
        {'name': 'energy', 'chance': 5, 'amount': 500},
        {'name': 'soap', 'chance': 5, 'amount': 200},
        {'name': 'common', 'chance': 5, 'amount': 1},
        {'name': 'set', 'chance': 30, 'amount': 1},
        {'name': 'tickets','chance': 5, 'amount': 500},
        {'name': 'sc', 'chance': 20, 'amount': [random.randint(9000, 15000), random.randint(9000, 15000)]},
        {'name': 'damage', 'chance': 15, 'amount': random.randint(7000, 9000)},
        {'name': 'ct', 'chance': 15, 'amount': [random.randint(300, 500), random.randint(300, 500)]},
    ]

    total_chance = sum(reward['chance'] for reward in rewards)

    rand = random.uniform(0, total_chance)

    current_sum = 0
    for reward in rewards:
        current_sum += reward['chance']
        if rand <= current_sum:
            return reward
