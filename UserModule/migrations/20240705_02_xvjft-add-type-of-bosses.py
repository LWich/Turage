"""
add type of bosses
"""

from yoyo import step

__depends__ = {'20240705_01_YmWRW-add-new-fields-to-bosses'}

UPGRADE = """
ALTER TABLE bosses
ADD COLUMN type VARCHAR DEFAULT 'common'
"""

DOWNGRADE = """
ALTER TABLE bosses
DROP COLUMN type
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
