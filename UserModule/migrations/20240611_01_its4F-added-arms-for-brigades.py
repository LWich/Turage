"""
added arms for brigades
"""

from yoyo import step

__depends__ = {'20240610_01_dzQ8I-add-news-table'}

UPGRADE = """
ALTER TABLE brigades ADD COLUMN arms VARCHAR DEFAULT '';
"""

steps = [
    step(UPGRADE, "")
]
