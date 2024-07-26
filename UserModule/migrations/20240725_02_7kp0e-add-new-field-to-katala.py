"""
add new field to katala
"""

from yoyo import step

__depends__ = {'20240725_01_qAZm8-add-new-field-to-bosses'}

UPGRADE = """
ALTER TABLE katala
ADD COLUMN IF NOT EXISTS last_take_jackpot TIMESTAMP;
"""

DOWNGRADE = """"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
