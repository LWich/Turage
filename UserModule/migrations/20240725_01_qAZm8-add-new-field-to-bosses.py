"""
add new field to bosses
"""

from yoyo import step

__depends__ = {'20240724_01_kODz2-add-book-of-talants'}

UPGRADE = """
ALTER TABLE bosses
ADD COLUMN boss_id_key INTEGER REFERENCES bosses(id);
"""

DOWNGRADE = """"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
