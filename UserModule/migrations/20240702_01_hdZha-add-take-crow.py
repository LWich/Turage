"""
add take crow
"""

from yoyo import step

__depends__ = {'20240630_02_v42qK-add-name-to-boss'}

UPGRADE = """
ALTER TABLE users
ADD COLUMN IF NOT EXISTS take_crow TIMESTAMP
"""

DOWNGRADE = """
ALTER TABLE users
DROP COLUMN take_crow
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
