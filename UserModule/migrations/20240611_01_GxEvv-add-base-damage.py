"""
add base damage
"""

from yoyo import step

__depends__ = {'20240610_01_dzQ8I-add-news-table'}

UPGRADE = """
ALTER TABLE users 
ADD COLUMN IF NOT EXISTS knife_damage INTEGER DEFAULT 30,
ADD COLUMN IF NOT EXISTS makeshift_damage INTEGER DEFAULT 50,
ADD COLUMN IF NOT EXISTS poison_damage INTEGER DEFAULT 120
"""

DOWNGRADE = """
ALTER TABLE users
DROP COLUMN knife_damage,
DROP COLUMN makeshift_damage,
DROP COLUMN poison_damage
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
