"""
add resources to bosses
"""

from yoyo import step

__depends__ = {'20240614_01_FX2sp-create-elements-for-quests'}

UPGRADE = """
ALTER TABLE bosses
ADD COLUMN IF NOT EXISTS rubles INTEGER DEFAULT 0,
ADD COLUMN IF NOT EXISTS soap INTEGER DEFAULT 0
"""

DOWNGRADE = """
ALTER TABLE bosses
DROP COLUMN rubles,
DROP COLUMN soap
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
