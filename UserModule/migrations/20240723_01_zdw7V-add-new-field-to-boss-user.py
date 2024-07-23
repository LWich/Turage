"""
add new field to boss user
"""

from yoyo import step

__depends__ = {'20240722_01_UnJaa-add-new-field-to-bosses'}

UPGRADE = """
ALTER TABLE bosses_users
ADD COLUMN achievements_4 INTEGER DEFAULT 0;
"""

DOWNGRADE = """"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
