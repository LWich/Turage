"""
add rewards for diffrence levels of bosses
"""

from yoyo import step

__depends__ = {'20240702_01_hdZha-add-take-crow'}

UPGRADE = """
ALTER TABLE bosses
ADD COLUMN authority_2 INTEGER DEFAULT 0,
ADD COLUMN authority_3 INTEGER DEFAULT 0,
ADD COLUMN cigarettes_2 INTEGER DEFAULT 0,
ADD COLUMN cigarettes_3 INTEGER DEFAULT 0,
ADD COLUMN sugar_2 INTEGER DEFAULT 0,
ADD COLUMN sugar_3 INTEGER DEFAULT 0,
ADD COLUMN toilet_paper_2 INTEGER DEFAULT 0,
ADD COLUMN toilet_paper_3 INTEGER DEFAULT 0,
ADD COLUMN soap_2 INTEGER DEFAULT 0,
ADD COLUMN soap_3 INTEGER DEFAULT 0,
ADD COLUMN item_id_2 INTEGER REFERENCES items(id),
ADD COLUMN item_id_3 INTEGER REFERENCES items(id)
"""

DOWNGRADE = """"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
