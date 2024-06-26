"""
fix interaction
"""

from yoyo import step

__depends__ = {'20240626_01_1rZJq-add-expires-to-users-items'}

UPGRADE = """
ALTER TABLE users
DROP COLUMN last_interaction,
ADD COLUMN interaction TEXT DEFAULT '[]'
"""

DOWNGRADE = """"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
