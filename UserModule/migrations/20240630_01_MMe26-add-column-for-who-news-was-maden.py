"""
add column for who news was maden
"""

from yoyo import step

__depends__ = {'20240626_02_yuj3Q-fix-interaction'}

UPGRADE = """
ALTER TABLE news
ADD COLUMN IF NOT EXISTS receiver INTEGER REFERENCES users(id) ON DELETE CASCADE
"""

DOWNGRADE = """
ALTER TABLE news
DROP COLUMN receiver
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
