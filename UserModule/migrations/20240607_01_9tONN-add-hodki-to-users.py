"""
Add hodki to users
"""

from yoyo import step

__depends__ = {'20240603_01_fT4Ny-create-bosses-tables', '20240604_01_7mi9B-add-items-amount'}


UPGRADE = """
ALTER TABLE users
ADD COLUMN IF NOT EXISTS has_zapret BOOLEAN DEFAULT false,
ADD COLUMN IF NOT EXISTS take_zapret DATE ,
ADD COLUMN IF NOT EXISTS zapret_type INTEGER DEFAULT 0; 
"""

DOWNGRADE = """
ALTER TABLE users 
DROP COLUMN has_zapret,
DROP COLUMN take_zapret,
DROP COLUMN zapret_type;
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
