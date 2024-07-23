"""
add new fields to bosses
"""

from yoyo import step

__depends__ = {'20240723_01_zdw7V-add-new-field-to-boss-user'}

UPGRADE = """
ALTER TABLE bosses
ADD COLUMN rubles_2 INTEGER DEFAULT 0,
ADD COLUMN rubles_3 INTEGER DEFAULT 0,
ADD COLUMN rubles_4 INTEGER DEFAULT 0;
"""

DOWNGRADE = """"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
