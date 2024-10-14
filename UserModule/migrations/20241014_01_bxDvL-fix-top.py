"""
fix top
"""

from yoyo import step

__depends__ = {'20240925_01_V9tnz-delete-fields-from-boss-sessions-hubs'}

UPGRADE = '''
ALTER TABLE bosses_sessions
ADD COLUMN past_damage TEXT;
'''

DOWNGRADE = ''''''

steps = [
    step(UPGRADE, DOWNGRADE)
]
