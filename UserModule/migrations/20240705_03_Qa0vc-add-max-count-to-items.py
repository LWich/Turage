"""
add max count to items
"""

from yoyo import step

__depends__ = {'20240705_02_xvjft-add-type-of-bosses'}

UPGRADE = """
ALTER TABLE items
ADD COLUMN max_count INTEGER DEFAULT 0;

ALTER TABLE bosses
DROP COLUMN boss_set;
"""

DOWNGRADE = """
ALTER TABLE items
DROP COLUMN max_count

ALTER TABLE bosses
ADD COLUMN boss_set INTEGER DEFAULT 0;
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
