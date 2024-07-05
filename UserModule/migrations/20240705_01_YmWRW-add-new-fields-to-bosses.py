"""
add new fields to bosses
"""

from yoyo import step

__depends__ = {'20240703_02_hLqXC-update-boss-session-for-multiplayer'}

UPGRADE = """
ALTER TABLE bosses
ADD COLUMN knife_2 INTEGER DEFAULT 0,
ADD COLUMN knife_3 INTEGER DEFAULT 0,
ADD COLUMN poison_2 INTEGER DEFAULT 0,
ADD COLUMN poison_3 INTEGER DEFAULT 0,
ADD COLUMN makeshift_2 INTEGER DEFAULT 0,
ADD COLUMN makeshift_3 INTEGER DEFAULT 0
"""

DOWNGRADE = """
ALTER TABLE bosses
DROP COLUMN knife_2,
DROP COLUMN knife_3,
DROP COLUMN poison_2,
DROP COLUMN poison_3,
DROP COLUMN makeshift_2,
DROP COLUMN makeshfit_3
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
