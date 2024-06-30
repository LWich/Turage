"""
add name to boss
"""

from yoyo import step

__depends__ = {'20240630_01_MMe26-add-column-for-who-news-was-maden'}

UPGRADE = """
ALTER TABLE bosses
ADD COLUMN IF NOT EXISTS name VARCHAR NOT NULL
"""

DOWNGRADE = """
ALTER TABLE bosses
DROP COLUMN name
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
