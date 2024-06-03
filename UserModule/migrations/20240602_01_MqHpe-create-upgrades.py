"""
create upgrades
"""

from yoyo import step

__depends__ = {'20240531_01_icuNj-create-brigade-users'}

UPGRADE = """
CREATE TABLE upgrades (
    user_id INTEGER PRIMARY KEY,
    energy_milk INTEGER DEFAULT 0,
    energy_2milk INTEGER DEFAULT 0,
    energy_3milk INTEGER DEFAULT 0,
    boss_time_soap INTEGER DEFAULT 0,
    boss_time_2soap INTEGER DEFAULT 0,
    boss_krit_rub INTEGER DEFAULT 0,
    boss_krit_2rub INTEGER DEFAULT 0,
    boss_krit_3rub INTEGER DEFAULT 0,
    damage_knife_sugar INTEGER DEFAULT 0,
    damage_knife_2sugar INTEGER DEFAULT 0,
    damage_poison_cig INTEGER DEFAULT 0,
    damage_poison_2cig INTEGER DEFAULT 0,
    damage_poison_3cig INTEGER DEFAULT 0,
    damage_makeshift_paper INTEGER DEFAULT 0,
    damage_makeshift_2paper INTEGER DEFAULT 0,
    second_boss_time_soap INTEGER DEFAULT 0,
    second_energy_milk INTEGER DEFAULT 0,
    second_damage_knife_sugar INTEGER DEFAULT 0,
    second_damage_makeshift_rubles INTEGER DEFAULT 0,
    second_damage_poison_cig INTEGER DEFAULT 0,
    second_damage_makeshift_poison_cig INTEGER DEFAULT 0
);
"""

DOWNGRADE = """DROP TABLE upgrades;"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
