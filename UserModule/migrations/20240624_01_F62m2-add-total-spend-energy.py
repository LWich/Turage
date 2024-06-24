"""
add total_spend_energy
"""

from yoyo import step

__depends__ = {'20240623_01_brsKO-add-krisha'}

UPGRADE = """
ALTER TABLE users
ADD COLUMN IF NOT EXISTS total_spend_energy INTEGER DEFAULT 0
"""

DOWNGRADE = """
ALTER TABLE users
DROP COLUMN total_spend_energy
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
