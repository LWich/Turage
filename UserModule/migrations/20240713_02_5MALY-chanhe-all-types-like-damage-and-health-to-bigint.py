"""
change all types like damage and health to bigint
"""

from yoyo import step

__depends__ = {'20240713_01_4QSvg-add-field-to-items'}

UPGRADE = """
ALTER TABLE users
ALTER COLUMN knife_damage TYPE BIGINT,
ALTER COLUMN makeshift_damage TYPE BIGINT,
ALTER COLUMN poison_damage TYPE BIGINT,
ALTER COLUMN total_damage TYPE BIGINT;
"""

DOWNGRADE = """
ALTER TABLE users
DROP COLUMN knife_damage,
DROP COLUMN poison_damage,
DROP COLUMN makeshift_damage,
DROP COLUMN total_damage;
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
