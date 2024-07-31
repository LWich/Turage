"""
add stages of boss
"""

from yoyo import step

__depends__ = {'20240726_01_X9OSo-add-new-field-to-poker'}

UPGRADE = """
ALTER TABLE bosses
ADD COLUMN image_2 VARCHAR,
ADD COLUMN image_3 VARCHAR,
ADD COLUMN image_4 VARCHAR
"""

DOWNGRADE = """"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
