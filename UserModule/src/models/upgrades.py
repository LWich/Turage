import sqlalchemy as sa
import storage.db as db


class Upgrades(db.Base):
    __tablename__ = 'upgrades'
    user_id = sa.Column('user_id', sa.Integer, primary_key=True)
    energy_milk = sa.Column('energy_milk', sa.Integer)
    energy_2milk = sa.Column('energy_2milk', sa.Integer)
    energy_3milk = sa.Column('energy_3milk', sa.Integer)
    boss_time_soap = sa.Column('boss_time_soap', sa.Integer)
    boss_time_2soap = sa.Column('boss_time_2soap', sa.Integer)
    boss_krit_rub = sa.Column('boss_krit_rub', sa.Integer)
    boss_krit_2rub = sa.Column('boss_krit_2rub', sa.Integer)
    boss_krit_3rub = sa.Column('boss_krit_3rub', sa.Integer)
    damage_knife_sugar = sa.Column('damage_knife_sugar', sa.Integer)
    damage_knife_2sugar = sa.Column('damage_knife_2sugar', sa.Integer)
    damage_poison_cig = sa.Column('damage_poison_cig', sa.Integer)
    damage_poison_2cig = sa.Column('damage_poison_2cig', sa.Integer)
    damage_poison_3cig = sa.Column('damage_poison_3cig', sa.Integer)
    damage_makeshift_paper = sa.Column('damage_makeshift_paper', sa.Integer)
    damage_makeshift_2paper = sa.Column('damage_makeshift_2paper', sa.Integer)
    second_time = sa.Column("second_boss_time_soap", sa.Integer)
    second_energy = sa.Column("second_energy_milk", sa.Integer)
    second_knife = sa.Column("second_damage_knife_sugar", sa.Integer)
    second_makeshift = sa.Column("second_damage_makeshift_rubles", sa.Integer)
    second_poison = sa.Column("second_damage_poison_cig", sa.Integer)
    second_makeshift_poison = sa.Column("second_damage_makeshift_poison_cig", sa.Integer)