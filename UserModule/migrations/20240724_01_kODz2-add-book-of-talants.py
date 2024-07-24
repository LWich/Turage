"""
add book of talants
"""

from yoyo import step

__depends__ = {'20240723_02_ZOZuM-add-new-fields-to-bosses'}

UPGRADE = """
ALTER TABLE users 
ADD COLUMN IF NOT EXISTS skills TEXT DEFAULT '{"skill_1": "", "skill_2": "", "skill_3": ""}'
"""

DOWNGRADE = """
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
