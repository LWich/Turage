"""
added shodnyak
"""

from yoyo import step

__depends__ = {'20240619_01_QB3eS-last-interaction-with-user'}

UPGRADE = """CREATE TABLE shod_tasks (
    id SERIAL PRIMARY KEY,
    award INTEGER,
    description VARCHAR,
    cost VARCHAR
);
CREATE TABLE brigades_and_tasks (
    brigade_id INTEGER NOT NULL,
    task_id INTEGER NOT NULL,
    user_id INTEGER,
    done BOOLEAN DEFAULT FALSE
);
CREATE TABLE shod_event (
    id SERIAL PRIMARY KEY,
    start_date TIMESTAMP,
    awards_gathering BOOLEAN DEFAULT FALSE
);
INSERT INTO shod_event (start_date) VALUES ('2024-06-17 00:00:00');
"""

DOWNGRADE = """
DROP TABLE brigades_and_tasks;
DROP TABLE shod_tasks;
DROP TABLE shod_event;
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
