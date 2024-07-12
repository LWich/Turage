"""
add new field to users
"""

from yoyo import step

__depends__ = {'20240711_01_mNtG1-new-field-to-users'}

UPGRADE = """
ALTER TABLE users
ADD COLUMN IF NOT EXISTS last_fight_status INTEGER DEFAULT 0;
"""

DOWNGRADE = """
ALTER TABLE users
DROP COLUMN last_fight_status;
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
