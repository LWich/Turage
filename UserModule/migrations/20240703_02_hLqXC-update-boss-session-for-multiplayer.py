"""
update  boss session for multiplayer
"""

from yoyo import step

__depends__ = {'20240703_01_DZ491-add-rewards-for-diffrence-levels-of-bosses'}

UPGRADE = """
CREATE TABLE boss_sessions_hubs (
    id SERIAL PRIMARY KEY,
    owner_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    boss_id INTEGER REFERENCES bosses(id) ON DELETE CASCADE,
    health BIGINT DEFAULT 0,
    level INTEGER DEFAULT 1,
    time TIME NOT NULL,
    start_fight TIMESTAMP NOT NULL,
    type VARCHAR DEFAULT 'common'
);

ALTER TABLE bosses_sessions
DROP COLUMN boss_id,
DROP COLUMN health,
DROP COLUMN time,
ADD COLUMN hub_id INTEGER REFERENCES boss_sessions_hubs(id) ON DELETE CASCADE
"""

DOWNGRADE = """"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
