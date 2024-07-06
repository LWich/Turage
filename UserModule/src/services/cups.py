from random import choice, randint, uniform


def generate_cups() -> dict:
    rewards = [
        {'name': 'soap', 'chance': 5, 'amount': randint(30, 60)},
        {'name': 'common', 'chance': 5, 'amount': 0},
        {'name': 'keys', 'chance': 25, 'amount': 0},
        {'name': 'x3','chance': 5, 'amount': 0},
        {'name': 'sc', 'chance': 20, 'amount': [randint(2000, 4000), randint(2000, 4000)]},
        {'name': 'damage', 'chance': 20, 'amount': randint(2000, 4000)},
        {'name': 'ct', 'chance': 20, 'amount': [randint(500, 1000), randint(500, 1000)]},
    ]

    total_chance = sum(reward['chance'] for reward in rewards)

    result = {}

    for i in range(1, 13):
        rand = uniform(0, total_chance)

        current_sum = 0
        for reward in rewards:
            current_sum += reward['chance']
            if rand <= current_sum:
                name = reward['name']
                if name == 'ct':
                    name = choice(['condensed_milk', 'toilet_paper'])
                elif name == 'sc':
                    name = choice(['sugar', 'cigarettes'])
                elif name == 'damage':
                    name = choice(['poison', 'knife', 'makeshift'])
                result[f'cup_{i}'] = name
                break
    return result
