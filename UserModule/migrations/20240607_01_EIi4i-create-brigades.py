"""
create brigades
"""

from yoyo import step

__depends__ = {'20240604_01_7mi9B-add-items-amount'}

UPGRADE = """
CREATE TABLE brigades (
    id SERIAL PRIMARY KEY,
    name VARCHAR NOT NULL,
    max_members INTEGER DEFAULT 30,
    members INTEGER DEFAULT 1,
    icon VARCHAR NOT NULL DEFAULT '',
    talent_a INTEGER DEFAULT 0,
    talent_b INTEGER DEFAULT 0,
    talent_c INTEGER DEFAULT 0,
    requirements VARCHAR DEFAULT '{}'
);
CREATE TABLE brigades_news (
    brigade_id INTEGER NOT NULL,
    news VARCHAR NOT NULL,
    date DATE NOT NULL
);
"""

DOWNGRADE = """
DROP TABLE brigades;
DROP TABLE brigades_news;
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
