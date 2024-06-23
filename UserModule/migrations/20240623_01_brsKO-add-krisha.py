"""
add krisha
"""

from yoyo import step

__depends__ = {'20240621_01_a5N73-added-shodnyak'}

UPGRADE = """
ALTER TABLE resources 
ADD COLUMN IF NOT EXISTS krisha INTEGER DEFAULT 0
"""

DOWNGRADE = """
ALTER TABLE resources
DROP COLUMN krisha
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
