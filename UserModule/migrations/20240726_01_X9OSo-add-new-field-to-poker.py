"""
add new field to poker

"""

from yoyo import step

__depends__ = {'20240725_02_7kp0e-add-new-field-to-katala'}

UPGRADE = """
ALTER TABLE poker
ADD COLUMN combination INTEGER DEFAULT 0,
ADD COLUMN last_take_combination TIMESTAMP
"""

DOWNGRADE = """"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
