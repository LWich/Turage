"""
Create table users, resources and commons_user
"""

from yoyo import step

__depends__ = {'20240519_01_YTHSd-create-commons'}


UPGRADE = """
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    first_name VARCHAR NOT NULL,
    last_name VARCHAR NOT NULL,
    image VARCHAR NOT NULL
);

CREATE TABLE IF NOT EXISTS resources (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    energy INTEGER DEFAULT 0,
    poison INTEGER DEFAULT 0,
    makeshift INTEGER DEFAULT 0,
    knife INTEGER DEFAULT 0,
    strength INTEGER DEFAULT 0,
    cigarettes INTEGER DEFAULT 0,
    authority INTEGER DEFAULT 0,
    rubles INTEGER DEFAULT 0,
    sugar INTEGER DEFAULT 0,
    match INTEGER DEFAULT 0,
    condensed_milk INTEGER DEFAULT 0,
    soap INTEGER DEFAULT 0,
    toilet_paper INTEGER DEFAULT 0,
    tickets INTEGER DEFAULT 0,
    chips INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS commons_user (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    common_id INTEGER REFERENCES commons(id) ON DELETE CASCADE,
    days INTEGER DEFAULT 30,
    take_date DATE
);
"""

DOWNGRADE = """
DROP TABLE users CASCADE;
DROP TABLE resources;
DROP TABLE commons_user;
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]