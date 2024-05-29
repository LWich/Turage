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

CREATE TABLE IF NOT EXISTS cards_users (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    category_id INTEGER REFERENCES cards_categories(id) ON DELETE CASCADE,
    amount_1 INTEGER DEFAULT 0,
    amount_2 INTEGER DEFAULT 0,
    amount_3 INTEGER DEFAULT 0,
    amount_4 INTEGER DEFAULT 0,
    amount_5 INTEGER DEFAULT 0,
    amount_6 INTEGER DEFAULT 0,
    amount_7 INTEGER DEFAULT 0
);
"""

DOWNGRADE = """
DROP TABLE cards_categories;
DROP TABLE cards_users;
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
