"""
create poker
"""

from yoyo import step

__depends__ = {'20240522_01_l3QBi-katala-table', '20240523_01_QN5GC-create-jail'}

UPGRADE = """
CREATE TABLE IF NOT EXISTS poker (
    user_id SERIAL PRIMARY KEY,
    current_day VARCHAR NOT NULL,
    games_today INTEGER NOT NULL,
    games_total INTEGER NOT NULL DEFAULT 0,
    in_process BOOLEAN NOT NULL,
    level INTEGER NOT NULL DEFAULT 1,
    changes INTEGER DEFAULT 0,
    cards VARCHAR
);"""

DOWNGRADE = """
DROP TABLE poker;"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
