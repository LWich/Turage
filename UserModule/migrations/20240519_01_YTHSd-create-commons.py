"""
Create table commons
"""

from yoyo import step

depends = {}

UPGRADE = """
CREATE TABLE IF NOT EXISTS commons (
    id SERIAL PRIMARY KEY,
    price INTEGER DEFAULT 0,   
    energy INTEGER DEFAULT 0,
    poison INTEGER DEFAULT 0,
    makeshift INTEGER DEFAULT 0,
    knife INTEGER DEFAULT 0,
    strength INTEGER DEFAULT 0,
    cigarettes INTEGER DEFAULT 0,
    rubles INTEGER DEFAULT 0,
    condensed_milk INTEGER DEFAULT 0,
    toilet_paper INTEGER DEFAULT 0,
    chips INTEGER DEFAULT 0
);

INSERT INTO commons (price, energy, poison, makeshift, knife, strength, 
cigarettes, rubles, condensed_milk, toilet_paper, chips) VALUES 
(400, 0, 100, 100, 100, 40000000, 100000, 400, 50, 200, 1), 
(600, 0, 500, 500, 500, 60000000, 300000, 600, 100, 300, 2),
(800, 250, 1000, 1000, 1000, 80000000, 500000, 800, 150, 400, 3),
(1000, 500, 2000, 2000, 2000, 100000000, 750000, 1200, 500, 500, 4);
"""

DOWNGRADE = """
DROP TABLE commons;
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]