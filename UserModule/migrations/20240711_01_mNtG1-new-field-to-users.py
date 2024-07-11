"""
new field to users
"""

from yoyo import step

__depends__ = {'20240709_01_sDCXa-add-new-field-to-items'}

UPGRADE = """
ALTER TABLE users
ADD COLUMN IF NOT EXISTS krisha TEXT DEFAULT '[]';
"""

DOWNGRADE = """
ALTER TABLE users
DROP COLUMN krisha;
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
