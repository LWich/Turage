"""
Create jail
"""

from yoyo import step

__depends__ = {'20240521_01_q4Z4j-create-items'}

UPGRADE = """
CREATE TABLE IF NOT EXISTS jails (
    id SERIAL PRIMARY KEY,
    energy INTEGER DEFAULT 0,
    image VARCHAR NOT NULL,
    name VARCHAR NOT NULL
);

CREATE TABLE IF NOT EXISTS jail_loupes (
    id SERIAL PRIMARY KEY,
    jail_id INTEGER REFERENCES jails(id) ON DELETE CASCADE,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    amount_1 INTEGER DEFAULT 0,
    amount_2 INTEGER DEFAULT 0,
    amount_3 INTEGER DEFAULT 0,
    amount_4 INTEGER DEFAULT 0,
    amount_5 INTEGER DEFAULT 0,
    amount_6 INTEGER DEFAULT 0
);
"""

DOWNGRADE = """
DROP TABLE jails CASCADE;
DROP TABLE jail_loupes;
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
