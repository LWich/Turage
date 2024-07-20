"""
add background to bosses
"""

from yoyo import step

__depends__ = {'20240716_03_za4Hh-add-total-knife-makeshift-and-poison'}

UPGRADE = """
ALTER TABLE bosses
ADD COLUMN IF NOT EXISTS background VARCHAR;
"""

DOWNGRADE = """
ALTER TABLE bosses 
DROP COLUMN background;
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]

