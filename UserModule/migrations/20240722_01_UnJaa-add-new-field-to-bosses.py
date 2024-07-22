"""
add new field to bosses
"""

from yoyo import step

__depends__ = {'20240720_01_AGFav-add-background-to-bosses'}

UPGRADE = """
ALTER TABLE bosses
ADD COLUMN authority_4 INTEGER DEFAULT 0,
ADD COLUMN cigarettes_4 INTEGER DEFAULT 0,
ADD COLUMN sugar_4 INTEGER DEFAULT 0,
ADD COLUMN toilet_paper_4 INTEGER DEFAULT 0,
ADD COLUMN soap_4 INTEGER DEFAULT 0,
ADD COLUMN item_id_4 INTEGER REFERENCES items(id),
ADD COLUMN knife_4 INTEGER DEFAULT 0,
ADD COLUMN poison_4 INTEGER DEFAULT 0,
ADD COLUMN makeshift_4 INTEGER DEFAULT 0
"""

DOWNGRADE = """"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
