"""
add limit to bosses users
"""

from yoyo import step

__depends__ = {'20240716_01_aZh9b-add-max-energy'}

UPGRADE = """
ALTER TABLE bosses_users
ADD COLUMN IF NOT EXISTS boss_limit INTEGER DEFAULT 6;

ALTER TABLE users
ADD COLUMN IF NOT EXISTS max_limit INTEGER DEFAULT 6,
DROP COLUMN bosses;
"""

DOWNGRADE = """
ALTER TABLE bosses_users
DROP COLUMN limit;
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
