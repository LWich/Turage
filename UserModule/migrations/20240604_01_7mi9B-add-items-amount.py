"""
add items amount
"""

from yoyo import step

__depends__ = {'20240530_01_I2pQd-create-cups', '20240602_01_MqHpe-create-upgrades'}

UPGRADE = """ALTER TABLE users_and_items ADD COLUMN IF NOT EXISTS amount INTEGER DEFAULT 1;"""

DOWNGRADE = """"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
