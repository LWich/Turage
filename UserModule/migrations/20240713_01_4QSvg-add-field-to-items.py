"""
add field to items
"""

from yoyo import step

__depends__ = {'20240712_01_ofjLm-add-new-field-to-users'}

UPGRADE = """
ALTER TABLE items 
ADD COLUMN IF NOT EXISTS description TEXT;
"""

DOWNGRADE = """
ALTER TABLE items
DROP COLUMN description DEFAULT '';
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
