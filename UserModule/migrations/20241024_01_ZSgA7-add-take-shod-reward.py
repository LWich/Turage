"""
add take shod reward
"""

from yoyo import step

__depends__ = {'20241014_01_bxDvL-fix-top'}

UPGRADE = """
ALTER TABLE users  
ADD COLUMN take_shod_reward BOOLEAN NOT NULL DEFAULT FALSE;
"""

DOWNGRADE = """"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
