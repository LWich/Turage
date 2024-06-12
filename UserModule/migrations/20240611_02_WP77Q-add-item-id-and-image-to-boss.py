"""
add item id and image to boss
"""

from yoyo import step

__depends__ = {'20240611_01_GxEvv-add-base-damage'}

UPGRADE = """
ALTER TABLE bosses
ADD COLUMN IF NOT EXISTS image VARCHAR,
ADD COLUMN IF NOT EXISTS item_id INTEGER REFERENCES items(id)
"""

DOWNGRADE = """
ALTER TABLE bosses 
DROP COLUMN image,
DROP COLUMN item_id
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
