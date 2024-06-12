"""
add talant to table
"""

from yoyo import step

__depends__ = {'20240611_02_WP77Q-add-item-id-and-image-to-boss'}

UPGRADE = """
ALTER TABLE users 
ADD COLUMN IF NOT EXISTS total_talant_points INTEGER DEFAULT 0,
ADD COLUMN IF NOT EXISTS talant_points INTEGER DEFAULT 0,
ADD COLUMN IF NOT EXISTS total_damage INTEGER DEFAULT 0
"""

DOWNGRADE = """
ALTER TABLE users 
DROP COLUMN total_talant_points,
DROP COLUMN total_damage,
DROP COLUMN takant_points
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
