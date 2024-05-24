"""

"""

from yoyo import step

__depends__ = {'20240521_01_q4Z4j-create-items'}

UPGRADE = """
CREATE TABLE katala (
    user_id SERIAL PRIMARY KEY,
    games INTEGER NOT NULL DEFAULT 0,
    level INTEGER NOT NULL DEFAULT 1,
    free BOOLEAN NOT NULL DEFAULT TRUE,
    in_process BOOLEAN NOT NULL,
    changes INTEGER NOT NULL DEFAULT 0,
    cards VARCHAR,
    last_game VARCHAR
);"""

DOWNGRADE = """
DROP TABLE katala;"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
