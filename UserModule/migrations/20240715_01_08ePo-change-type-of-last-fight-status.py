"""
change type of last_fight_status
"""

from yoyo import step

__depends__ = {'20240713_02_5MALY-chanhe-all-types-like-damage-and-health-to-bigint'}

UPGRADE = """
ALTER TABLE users
DROP COLUMN last_fight_status,
ADD COLUMN last_fight_info TEXT DEFAULT '{"status": 0, "info": {}}';
"""

DOWNGRADE = """"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
