"""
Create table session auth_sessions
"""

from yoyo import step

__depends__ = {}

UPGRADE = """
CREATE TABLE IF NOT EXISTS auth_sessions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    refresh_token VARCHAR NOT NULL,
    expires_in REAL NOT NULL,
    vk_token VARCHAR
)
"""

DOWNGRADE = """
DROP TABLE auth_sessions
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
