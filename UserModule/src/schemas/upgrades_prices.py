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


class LevelResponse(BaseModel):
    level: str

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "levels": """"0,0,0,...,0"""
                }
            ]
        }
    }