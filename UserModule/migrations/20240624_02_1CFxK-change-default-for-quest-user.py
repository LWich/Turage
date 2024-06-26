"""
change default for quest user
"""

from yoyo import step

__depends__ = {'20240624_01_F62m2-add-total-spend-energy'}

UPGRADE = """
ALTER TABLE users
ALTER COLUMN quest
SET DEFAULT '{"total": 0, "amount": 0, "completed_days": [], "already_taked": []}';
"""

DOWNGRADE = """"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
