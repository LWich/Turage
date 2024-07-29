from fastapi import APIRouter, status, Depends, Query
from fastapi.responses import JSONResponse
import repositories.resources as resources_repository
import repositories.upgrades as upgrades_repository
from typing import Dict, Annotated
import utils.depends as depends
import storage.db as db
import schemas.base as base
import schemas.upgrades_prices as upgrades_prices
import json
from sqlalchemy.ext.asyncio.session import AsyncSession


router = APIRouter(prefix="/upgrades")
PARAMS = {
    "energy1": ["energy_milk", {"condensed_milk": 100}, "Увеличивает количество энергии на 100."],
    "energy2": ["energy_2milk", {"condensed_milk": 200}, "Увеличивает количество энергии на 100."],
    "energy3": ["energy_3milk", {"condensed_milk": 300}, "Увеличивает количество энергии на 100."],
    "time1": ["boss_time_soap", {"soap": 100}, "Увеличивает время битвы с боссом на 30 минут."],
    "time2": ["boss_time_2soap", {"soap": 200}, "Увеличивает время битвы с боссом на 30 минут."],
    "krit1": ["boss_krit_rub", {"rubles": 8000}, "Даёт +2% нанести критический урон боссу."],
    "krit2": ["boss_krit_2rub", {"rubles": 16000}, "Даёт +2% нанести критический урон боссу."],
    "krit3": ["boss_krit_3rub", {"rubles": 24000}, "Даёт +2% нанести критический урон боссу."],
    "knife1": ["damage_knife_sugar", {"sugar": 60000}, "Увеличивает урон атаки финкой на 2500."],
    "knife2": ["damage_knife_2sugar", {"sugar": 160000}, "Увеличивает урон атаки финкой на 2500."],
    "poison1": ["damage_poison_cig", {"cigarettes": 500000}, "Увеличивает урон атаки ядом на 2500."],
    "poison2": ["damage_poison_2cig", {"cigarettes": 1000000}, "Увеличивает урон атаки ядом на 2500."],
    "poison3": ["damage_poison_3cig", {"cigarettes": 2000000}, "Увеличивает урон атаки ядом на 2500."],
    "makeshift1": ["damage_makeshift_paper", {"toilet_paper": 10000}, "Увеличивает урон атаки самопалом на 2500."],
    "makeshift2": ["damage_makeshift_2paper", {"toilet_paper": 15000}, "Увеличивает урон атаки самопалом на 2500."],
    "second_time": ["second_boss_time_soap", {"soap": 100}, "Увеличение времени боя с боссом."],
    "second_energy": ["second_energy_milk", {"condensed_milk": 100}, "Увеличение максимальной энергии игрока."],
    "second_knife": ["second_damage_knife_sugar", {"sugar": 1000}, "Увеличение урона атаки финкой."],
    "second_makeshift": ["second_damage_makeshift_rubles", {"rubles": 300}, "Увеличение урона атаки самопалом."],
    "second_poison": ["second_damage_poison_cig", {"toilet_paper": 200}, "Увеличение урона атаки ядом."],
    "second_makeshift_poison": ["second_damage_makeshift_poison_cig", {"cigarettes": 500000}, "Увеличение урона атаки ядом и самопалом."]
}


@router.post("/increase", response_model=base.BaseResponse, description="Upgrade one of the available choices")
async def increase(param: Annotated[str | None, Query(description=f"""The field which is increased, one of following: {", ".join(PARAMS.keys())}""")],
                   payload: Dict = Depends(depends.get_payload),
                   session = Depends(db.get_session)):
    user_id = payload["user_id"]
    field, resource, _ = PARAMS[param]
    resource_repo = resources_repository.ResourcesRepository(session)
    upgrades_repo = upgrades_repository.UpgradesRepository(session)
    if not await resource_repo.has_enough_resources(user_id, resource):
        return JSONResponse(content=base.BaseResponse(message="Not enough resources").model_dump(), status_code=status.HTTP_400_BAD_REQUEST)
    if param.startswith('energy') or param == 'second_energy':
        upgrades = await upgrades_repo.get_levels(user_id, ['energy_milk', 'energy_2milk', 'energy_3milk',
                                                            'second_energy_milk'])
        name = PARAMS[param][0]
        if not name.startswith('second'):
            if getattr(upgrades, name) + 1 == 60:
                await resource_repo.update_recources(user_id, {'max_energy': 100})
        else:
            if getattr(upgrades, name) + 1 == 42:
                await resource_repo.update_recources(user_id, {'max_energy': 150})
    resource = {x: -y for x, y in resource.items()}
    await resource_repo.update_recources(user_id, resource)
    await upgrades_repo.upgrade(user_id, field)
    await session.commit()
    return JSONResponse(content=base.BaseResponse(message="Ok").model_dump())


@router.get("/levels", response_model=upgrades_prices.LevelsResponse, description=f"Returns level of players upgrades in order {", ".join(PARAMS.keys())}")
async def get_levels(payload: Dict = Depends(depends.get_payload),
                     session = Depends(db.get_session)):
    user_id = payload["user_id"]
    upgrades_repo = upgrades_repository.UpgradesRepository(session)
    if not await upgrades_repo.check_table(user_id):
        await upgrades_repo.setup_table(user_id)
    res = await upgrades_repo.get_levels(user_id, list(x[0] for x in PARAMS.values()))
    res = list(map(str, res))
    return JSONResponse(content=upgrades_prices.LevelsResponse(level=",".join(res)).model_dump(), status_code=status.HTTP_200_OK)


@router.get("/prices", response_model=upgrades_prices.UpgradesPricesResponse)
async def get_prices(payload: Dict = Depends(depends.get_payload),
                     session: AsyncSession = Depends(db.get_session)):
    params = {key: value[1] for key, value in PARAMS.items()}
    response = upgrades_prices.UpgradesPricesResponse(prices=json.dumps(params))
    return JSONResponse(content=response.model_dump(), status_code=status.HTTP_200_OK)


@router.get("/descriptions", response_model=upgrades_prices.DescriptionsResponse)
async def get_descriptions():
    params = {key: value[2] for key, value in PARAMS.items()}
    response = upgrades_prices.DescriptionsResponse(descriptions=json.dumps(params))
    return JSONResponse(content=response.model_dump(), status_code=status.HTTP_200_OK)


@router.get("/names", response_model=upgrades_prices.NamesResponse)
async def get_names():
    response = upgrades_prices.NamesResponse(names=",".join(list(PARAMS.keys())))
    return JSONResponse(content=response.model_dump(), status_code=status.HTTP_200_OK)


@router.get("/skill", response_model=upgrades_prices.UpgradeResponse, description="Returns information about player's skill")
async def get_skill(name: Annotated[str, Query(description=f"Name of skill, can be one of: {", ".join(PARAMS.keys())}")],
                    payload: Dict = Depends(depends.get_payload),
                    session: AsyncSession = Depends(db.get_session)):
    user_id = payload["user_id"]
    upgrades_repo = upgrades_repository.UpgradesRepository(session)
    if not await upgrades_repo.check_table(user_id):
        await upgrades_repo.setup_table(user_id)
    if PARAMS.get(name, None) is None:
        return JSONResponse(content=upgrades_prices.UpgradeResponse(error="Unknown upgrade name").model_dump(), status_code=status.HTTP_400_BAD_REQUEST)
    level = await upgrades_repo.get_levels(user_id, [PARAMS[name][0]])
    return JSONResponse(content=upgrades_prices.UpgradeResponse(name=name, level=level[0], cost=json.dumps(PARAMS[name][1]), description=PARAMS[name][2]).model_dump(), status_code=status.HTTP_200_OK)