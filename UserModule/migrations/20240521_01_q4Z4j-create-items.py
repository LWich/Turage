"""
create items
"""

from yoyo import step

__depends__ = {'20240519_02_GnZ8u-create-table-users-resources-and-commons-user'}

UPGRADE = """
CREATE TABLE IF NOT EXISTS items (
    id SERIAL PRIMARY KEY,
    type VARCHAR NOT NULL,
    name VARCHAR NOT NULL UNIQUE,
    image VARCHAR NOT NULL,
    cost VARCHAR NOT NULL,
    damage INTEGER DEFAULT 0,
    energy INTEGER DEFAULT 0,
    time INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS users_and_items (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    item_id INTEGER REFERENCES items(id) ON DELETE CASCADE,
    active BOOLEAN DEFAULT FALSE
);

INSERT INTO items (id, type, name, image, cost) VALUES (0, 'crow', 'crow', 'crow', '{"rubles": 1000}'),
(1, 'arms', 'keys', 'keys', '{"rubles": 1000}'),
(2, 'arms', 'cards', 'cards', '{"rubles": 1000}'),
(3, 'hat', 'cardsman hat', 'cardsman_hat', '{"rubles": 1000}'),
(4, 'pants', 'underpants', 'underpants', '{"rubles": 1000}')"""

DOWNGRADE = """
DROP TABLE items CASCADE;
DROP TABLE users_and_items;
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
