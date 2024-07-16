"""
add total knife, makeshift and poison
"""

from yoyo import step

__depends__ = {'20240716_02_s0A3g-add-limit-to-bosses-users'}

UPGRADE = """
ALTER TABLE bosses_sessions
ADD COLUMN IF NOT EXISTS total_knife_damage BIGINT DEFAULT 0,
ADD COLUMN IF NOT EXISTS total_makeshift_damage BIGINT DEFAULT 0,
ADD COLUMN IF NOT EXISTS total_poison_damage BIGINT DEFAULT 0;
"""

DOWNGRADE = """"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
