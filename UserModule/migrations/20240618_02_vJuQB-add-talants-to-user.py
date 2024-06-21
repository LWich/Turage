"""
add talants to user
"""

from yoyo import step

__depends__ = {'20240618_01_B27XU-add-count-attacks-bosses'}

UPGRADE = """
ALTER TABLE users
DROP COLUMN total_talant_points,
DROP COLUMN talant_points,
ADD COLUMN IF NOT EXISTS talants TEXT DEFAULT '{"total_talant_points": 0, "talant_points": 0, "stages": [[0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0, 0, 0], [0, 0, 0, 0]]}'
"""

DOWNGRADE = """
ALTER TABLE users
DROP COLUMN talants;
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
