from random import choice


def generate_cups() -> dict:
    resources = ['none', 'none', 'none', 'none', 'none',
                 'none', 'none', 'none', 'poison',
                 'sugar', 'makeshift', 'rubles', 'soap',
                 'sugar', 'makeshift', 'rubles', 'soap',
                 'knife', 'poison', 'toilet_paper',
                 'knife', 'toilet_paper', 'x3']
    return {
        'cup_1': choice(resources),
        'cup_2': choice(resources),
        'cup_3': choice(resources),
        'cup_4': choice(resources),
        'cup_5': choice(resources),
        'cup_6': choice(resources),
        'cup_7': choice(resources),
        'cup_8': choice(resources),
        'cup_9': choice(resources),
        'cup_10': choice(resources),
        'cup_11': choice(resources),
        'cup_12': choice(resources)
    }
