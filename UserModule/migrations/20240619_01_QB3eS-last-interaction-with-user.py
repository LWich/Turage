"""
last interaction with user
"""

from yoyo import step

__depends__ = {'20240618_02_vJuQB-add-talants-to-user'}

UPGRADE = """
ALTER TABLE users 
ADD COLUMN IF NOT EXISTS last_interaction DATE;
"""

DOWNGRADE = """
ALTER TABLE users
DROP COLUMN last_interaction;
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
