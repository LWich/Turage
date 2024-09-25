"""
delete fields from boss_sessions_hubs
"""

from yoyo import step

__depends__ = {'20240805_01_bL3Ec-create-table-rewards'}

UPGRADE = """
ALTER TABLE boss_sessions_hubs 
DROP COLUMN time,
DROP COLUMN start_fight;

ALTER TABLE bosses_users
ADD COLUMN time TIME,
ADD COLUMN start_fight TIMESTAMP;
"""

DOWNGRADE = """"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
