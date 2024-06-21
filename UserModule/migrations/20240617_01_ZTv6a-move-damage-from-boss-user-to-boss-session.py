"""
move damage from boss_user to boss_session
"""

from yoyo import step

__depends__ = {'20240614_02_v3mJd-add-resources-to-bosses'}

UPGRADE = """
ALTER TABLE bosses_users
DROP COLUMN damage;

ALTER TABLE bosses_sessions
ADD COLUMN damage BIGINT DEFAULT 0;
"""

DOWNGRADE = """
ALTER TABLE bosses_users
ADD COLUMN damage BIGINT DEFAULT 0;

ALTER TABLE bosses_sessions
DROP COLUMN damage;
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
