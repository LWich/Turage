"""
Create bosses tables
"""

from yoyo import step

__depends__ = {'20240530_01_I2pQd-create-cups'}

UPGRADE = """
CREATE TABLE bosses (
    id SERIAL PRIMARY KEY,
    health BIGINT DEFAULT 0,
    time TIME NOT NULL,
    poison INTEGER DEFAULT 0,
    makeshift INTEGER DEFAULT 0,
    knife INTEGER DEFAULT 0,
    toilet_paper INTEGER DEFAULT 0,
    sugar INTEGER DEFAULT 0,
    cigarettes INTEGER DEFAULT 0,
    authority INTEGER DEFAULT 0,
    boss_set INTEGER DEFAULT 0,
    keys INTEGER DEFAULT 0
);

CREATE TABLE bosses_users (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    boss_id INTEGER REFERENCES bosses(id) ON DELETE CASCADE,
    victories INTEGER DEFAULT 0,
    damage BIGINT DEFAULT 0,
    achievements_1 INTEGER DEFAULT 0,
    achievements_2 INTEGER DEFAULT 0,
    achievements_3 INTEGER DEFAULT 0
);

CREATE TABLE bosses_keys (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    boss_id INTEGER REFERENCES bosses(id) ON DELETE CASCADE,
    amount INTEGER DEFAULT 0
);

CREATE TABLE bosses_sessions(
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    boss_id INTEGER REFERENCES bosses(id) ON DELETE CASCADE,
    health BIGINT DEFAULT 0,
    time TIME NOT NULL,
    level INTEGER DEFAULT 1
);
"""

DOWNGRADE = """
DROP TABLE bosses;
DROP TABLE bosses_user;
DROP TABLE bosses_keys;
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
