from pydantic import BaseModel


class UpgradesPricesResponse(BaseModel):
    prices: str

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "prices": """"energy1": {"condensed_milk": 100},
                            "energy2": {"condensed_milk": 200},
                            "energy3": {"condensed_milk": 300},
                            "time1": {"soap": 100},
                            "time2": {"soap": 200},
                            "krit1": {"rubles": 8000},
                            "krit2": {"rubles": 16000},
                            "krit3": {"rubles": 24000},
                            "knife1": {"sugar": 60000},
                            "knife2": {"sugar": 160000},
                            "poison1": {"cigarettes": 500000},
                            "poison2": {"cigarettes": 1000000},
                            "poison3": {"cigarettes": 2000000},
                            "makeshift1": {"toilet_paper": 10000},
                            "makeshift2": {"toilet_paper": 15000},
                            "second_time": {"soap": 100},
                            "second_energy": {"condensed_milk": 100},
                            "second_knife": {"sugar": 1000},
                            "second_makeshift": {"rubles": 300},
                            "second_poison": {"toilet_paper": 200},
                            "second_makeshift_poison": {"cigarettes": 500000}"""
                }
            ]
        }
    }


class LevelsResponse(BaseModel):
    level: str

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "levels": """0,0,0,...,0"""
                }
            ]
        }
    }


class DescriptionsResponse(BaseModel):
    descriptions: str

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "descriptions": """ "Увеличивает количество энергии на 100.", "Увеличивает количество энергии на 100.",
                    "Увеличивает количество энергии на 100.", "Увеличивает время битвы с боссом на 30 минут.", "Увеличивает время битвы с боссом на 30 минут.", 
                    "Даёт +2% нанести критический урон боссу.", "Даёт +2% нанести критический урон боссу.", "Даёт +2% нанести критический урон боссу.", 
                    "Увеличивает урон атаки финкой на 2500.", "Увеличивает урон атаки финкой на 2500.", "Увеличивает урон атаки ядом на 2500.", 
                    "Увеличивает урон атаки ядом на 2500.", "Увеличивает урон атаки ядом на 2500.", "Увеличивает урон атаки самопалом на 2500.", 
                    "Увеличивает урон атаки самопалом на 2500.", "Увеличение времени боя с боссом.", "Увеличение максимальной энергии игрока.",
                    "Увеличение урона атаки финкой.", "Увеличение урона атаки самопалом.", "Увеличение урона атаки ядом.", "Увеличение урона атаки ядом и самопалом." """
                }
            ]
        }
    }


class NamesResponse(BaseModel):
    names: str

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "names": """ "energy1","energy2","energy3","time1","time2","krit1","krit2","krit3","knife1","knife2","poison1","poison2","poison3","makeshift1","makeshift2","second_time","second_energy","second_knife","second_makeshift","second_poison","second_makeshift_poison" """
                }
            ]
        }
    }


class UpgradeResponse(BaseModel):
    name: str | None = None
    level: int | None = None
    cost: str | None = None
    description: str | None = None
    error: str | None = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "name": "energy1",
                    "level": 1,
                    "cost": "{'rubles': 1000}",
                    "description": "Добавляет 100 к максимальному запасу энергии. Стоимость 1000 рублей.",
                    "error": ""
                }
            ]
        }
    }