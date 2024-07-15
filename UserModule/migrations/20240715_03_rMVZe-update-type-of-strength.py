"""
update type of strength
"""

from yoyo import step

__depends__ = {'20240715_02_5JEm0-fix-take-zapret'}

UPGRADE = """
ALTER TABLE resources
ALTER COLUMN strength TYPE BIGINT;
"""

DOWNGRADE = """"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
