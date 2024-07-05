"""
add last take rewards yard
"""

from yoyo import step

__depends__ = {'20240705_03_Qa0vc-add-max-count-to-items'}

UPGRADE = """
ALTER TABLE users
ADD COLUMN yard_rewards TIMESTAMP
"""

DOWNGRADE = """
ALTER TABLE users
DROP COLUMN yard_rewards TIMESTAMP
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
