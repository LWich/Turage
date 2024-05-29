"""
Add hodki to jail_loupes
"""

from yoyo import step

__depends__ = {'20240527_01_Xgxez-create-table-cards'}

UPGRADE = """
ALTER TABLE jail_loupes 
ADD COLUMN IF NOT EXISTS hodki INTEGER DEFAULT 0;

CREATE OR REPLACE FUNCTION update_amount()
RETURNS TRIGGER AS $$
BEGIN
IF NEW.amount_1 = 20 AND NEW.amount_2 = 20 AND NEW.amount_3 = 20 and NEW.amount_4 = 20 AND NEW.amount_5 = 20 AND NEW.amount_6 = 20 THEN
    NEW.amount_1 = 0;
    NEW.amount_2 = 0;
    NEW.amount_3 = 0;
    NEW.amount_4 = 0;
    NEW.amount_5 = 0;
    NEW.amount_6 = 0;
    NEW.hodki = OLD.hodki + 1;
    RETURN NEW;
ELSE
    RETURN NEW;
END IF;
END;
$$ LANGUAGE plpgsql;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 
        FROM pg_trigger
        WHERE tgname = 'update_amount_trigger'
    ) THEN 
        CREATE TRIGGER update_amount_trigger
        BEFORE UPDATE ON jail_loupes
        FOR EACH ROW
        EXECUTE PROCEDURE update_amount();
    END IF;
END
$$;
"""

DOWNGRADE = """
ALTER TABLE jail_loupes
DROP COLUMN hodki;
DROP TRIGGER update_amount_trigger;
DROP FUNCTION update_amount();
"""

steps = [
    step(UPGRADE, DOWNGRADE)
]
