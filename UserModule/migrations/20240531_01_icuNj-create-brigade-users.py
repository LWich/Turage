"""
create-brigade-users
"""

from yoyo import step

__depends__ = {'20240526_01_Utaw2-create-poker', '20240528_01_WkIdo-add-hodki-to-jail-loupes'}

UPGRADE = """
CREATE TABLE brigades_and_users (
    user_id INTEGER NOT NULL UNIQUE,
    brigade_id INTEGER NOT NULL,
    role VARCHAR NOT NULL
);
ALTER TABLE users_and_items DROP CONSTRAINT users_and_items_user_id_fkey;
ALTER TABLE users_and_items DROP CONSTRAINT users_and_items_item_id_fkey;
INSERT INTO items (id, type, name, image, cost) VALUES (0, 'crow', 'crow', 'crow', '{"rubles": 1000}'),
(1, 'arms', 'keys', 'keys', '{"rubles": 1000}'),
(2, 'arms', 'cards', 'cards', '{"rubles": 1000}'),
(3, 'hat', 'cardsman hat', 'cardsman_hat', '{"rubles": 1000}'),
(4, 'pants', 'underpants', 'underpants', '{"rubles": 1000}');
"""

DOWNGRADE = """
DROP TABLE brigades_and_users;
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
