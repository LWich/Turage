"""
fix take zapret
"""

from yoyo import step

__depends__ = {'20240715_01_08ePo-change-type-of-last-fight-status'}

UPGRADE = """
ALTER TABLE users
ALTER COLUMN take_zapret TYPE TIMESTAMP;
"""

DOWNGRADE = """"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
