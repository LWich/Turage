"""
add news table
"""

from yoyo import step

__depends__ = {'20240607_01_9tONN-add-hodki-to-users', '20240607_01_EIi4i-create-brigades'}

# TODO add datetime
UPGRADE = """
CREATE TABLE IF NOT EXISTS news (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    text TEXT,
    datetime TIMESTAMP
)
"""

DOWNGRADE = """
DROP TABLE news
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
