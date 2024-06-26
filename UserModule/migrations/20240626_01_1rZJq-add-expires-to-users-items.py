"""
add expires to users items
"""

from yoyo import step

__depends__ = {'20240624_02_1CFxK-change-default-for-quest-user'}

# TODO create repository
# TODO add to models
UPGRADE = """
ALTER TABLE users_and_items
ADD COLUMN IF NOT EXISTS expires TIMESTAMP
"""

DOWNGRADE = """
ALTER TABLE users_and_items
DROP COLUMN expires
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
