"""
add new field to items
"""

from yoyo import step

__depends__ = {'20240705_04_HRfNT-add-last-take-rewards-yard'}

UPGRADE = """
ALTER TABLE items
ADD COLUMN acquire_method VARCHAR DEFAULT 'resources';
"""

DOWNGRADE = """
ALTER TABLE items
DROP COLUMN acquire_method;
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
