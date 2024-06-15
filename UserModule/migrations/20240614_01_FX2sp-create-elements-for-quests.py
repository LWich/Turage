"""
Create elements for quests
"""

from yoyo import step

__depends__ = {'20240611_01_its4F-added-arms-for-brigades', '20240611_03_0aBBg-add-talant-to-table'}

UPGRADE = """
CREATE TABLE IF NOT EXISTS quests (
    id SERIAL PRIMARY KEY,
    name VARCHAR NOT NULL,
    type INTEGER DEFAULT 0,
    date DATE NOT NULL,
    amount INTEGER DEFAULT 0
);

ALTER TABLE users
ADD COLUMN IF NOT EXISTS quest TEXT DEFAULT '{"total": 0, "amount": 0, "completed_days": []}';
"""

DOWNGRADE = """
DROP TABLE quests;

ALTER TABLE users 
DROP COLUMN quest;
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
