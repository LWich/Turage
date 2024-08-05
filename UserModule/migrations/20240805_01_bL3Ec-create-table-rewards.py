"""
Create table rewards
"""

from yoyo import step

__depends__ = {'20240731_01_xT2f9-add-stages-of-boss'}

UPGRADE = """
CREATE TABLE rewards (
    id SERIAL PRIMARY KEY,
    soap BIGINT DEFAULT 0,
    damage BIGINT DEFAULT 0
);

INSERT INTO rewards (soap, damage) VALUES (0, 0);
"""

DOWNGRADE = """
DROP TABLE rewards;
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
