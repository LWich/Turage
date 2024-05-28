"""
Create table cards
"""

from yoyo import step

__depends__ = {'20240522_01_l3QBi-katala-table', '20240523_01_QN5GC-create-jail'}


UPGRADE = """
CREATE TABLE IF NOT EXISTS cards_categories (
    id SERIAL PRIMARY KEY,
    jail_id INTEGER REFERENCES jails(id) ON DELETE CASCADE,
    sugar INTEGER DEFAULT 0,
    cigarettes INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS cards (
    id SERIAL PRIMARY KEY,
    image VARCHAR NOT NULL,
    category_id INTEGER REFERENCES cards_categories(id) ON DELETE CASCADE,
    chance NUMERIC(3,2) CHECK (chance >= 0 AND chance <= 1)
);

CREATE TABLE IF NOT EXISTS cards_users (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    category_id INTEGER REFERENCES cards_categories(id) ON DELETE CASCADE,
    amount_1 INTEGER DEFAULT 0,
    card_1_id INTEGER REFERENCES cards(id) ON DELETE CASCADE,
    amount_2 INTEGER DEFAULT 0,
    card_2_id INTEGER REFERENCES cards(id) ON DELETE CASCADE,
    amount_3 INTEGER DEFAULT 0,
    card_3_id INTEGER REFERENCES cards(id) ON DELETE CASCADE,
    amount_4 INTEGER DEFAULT 0,
    card_4_id INTEGER REFERENCES cards(id) ON DELETE CASCADE,
    amount_5 INTEGER DEFAULT 0,
    card_5_id INTEGER REFERENCES cards(id) ON DELETE CASCADE,
    amount_6 INTEGER DEFAULT 0,
    card_6_id INTEGER REFERENCES cards(id) ON DELETE CASCADE,
    amount_7 INTEGER DEFAULT 0,
    card_7_id INTEGER REFERENCES cards(id) ON DELETE CASCADE
);
"""

DOWNGRADE = """
DROP TABLE cards_categories;
DROP TABLE cards;
DROP TABLE cards_users;
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
