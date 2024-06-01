"""
create cups
"""

from yoyo import step

__depends__ = {'20240526_01_Utaw2-create-poker', '20240528_01_WkIdo-add-hodki-to-jail-loupes'}


UPGRADE = """
CREATE TABLE IF NOT EXISTS cups (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    total_games INTEGER DEFAULT 0,
    jackpot_date DATE
);

CREATE TABLE IF NOT EXISTS cups_sessions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    cup_1 VARCHAR NOT NULL,
    cup_1_is_open BOOLEAN DEFAULT false,
    cup_2 VARCHAR NOT NULL,
    cup_2_is_open BOOLEAN DEFAULT false,
    cup_3 VARCHAR NOT NULL,
    cup_3_is_open BOOLEAN DEFAULT false,
    cup_4 VARCHAR NOT NULL,
    cup_4_is_open BOOLEAN DEFAULT false,
    cup_5 VARCHAR NOT NULL,
    cup_5_is_open BOOLEAN DEFAULT false,
    cup_6 VARCHAR NOT NULL,
    cup_6_is_open BOOLEAN DEFAULT false,
    cup_7 VARCHAR NOT NULL,
    cup_7_is_open BOOLEAN DEFAULT false,
    cup_8 VARCHAR NOT NULL,
    cup_8_is_open BOOLEAN DEFAULT false,
    cup_9 VARCHAR NOT NULL,
    cup_9_is_open BOOLEAN DEFAULT false,
    cup_10 VARCHAR NOT NULL,
    cup_10_is_open BOOLEAN DEFAULT false,
    cup_11 VARCHAR NOT NULL,
    cup_11_is_open BOOLEAN DEFAULT false,
    cup_12 VARCHAR NOT NULL,
    cup_12_is_open BOOLEAN DEFAULT false
);  
"""

DOWNGRADE = """
DROP TABLE cups;
DROP TABLE cups_sessions;
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
