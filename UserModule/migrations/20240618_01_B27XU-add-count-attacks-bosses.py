"""
add count attacks bosses
"""

from yoyo import step

__depends__ = {'20240617_01_ZTv6a-move-damage-from-boss-user-to-boss-session'}

UPGRADE = """
ALTER TABLE users
ADD COLUMN IF NOT EXISTS bosses TEXT DEFAULT '{"limit_attacks": 6, "max_limit_attacks": 6, "last_fight": ""}';
"""

DOWNGRADE = """
ALTER TABLE users
DROP COLUMN bosses;
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
