"""
add max energy
"""

from yoyo import step

__depends__ = {'20240715_03_rMVZe-update-type-of-strength'}

UPGRADE = """
ALTER TABLE resources 
ADD COLUMN IF NOT EXISTS max_energy INTEGER DEFAULT 100;
"""

DOWNGRADE = """"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
