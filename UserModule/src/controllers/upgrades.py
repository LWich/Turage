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
    "energy1": ["energy_milk", {"condensed_milk": 100}],
    "energy2": ["energy_2milk", {"condensed_milk": 200}],
    "energy3": ["energy_3milk", {"condensed_milk": 300}],
    "time1": ["boss_time_soap", {"soap": 100}],
    "time2": ["boss_time_2soap", {"soap": 200}],
    "krit1": ["boss_krit_rub", {"rubles": 8000}],
    "krit2": ["boss_krit_2rub", {"rubles": 16000}],
    "krit3": ["boss_krit_3rub", {"rubles": 24000}],
    "knife1": ["damage_knife_sugar", {"sugar": 60000}],
    "knife2": ["damage_knife_2sugar", {"sugar": 160000}],
    "poison1": ["damage_poison_cig", {"cigarettes": 500000}],
    "poison2": ["damage_poison_2cig", {"cigarettes": 1000000}],
    "poison3": ["damage_poison_3cig", {"cigarettes": 2000000}],
    "makeshift1": ["damage_makeshift_paper", {"toilet_paper": 10000}],
    "makeshift2": ["damage_makeshift_2paper", {"toilet_paper": 15000}],
    "second_time": ["second_boss_time_soap", {"soap": 100}],
    "second_energy": ["second_energy_milk", {"condensed_milk": 100}],
    "second_knife": ["second_damage_knife_sugar", {"sugar": 1000}],
    "second_makeshift": ["second_damage_makeshift_rubles", {"rubles": 300}],
    "second_poison": ["second_damage_poison_cig", {"toilet_paper": 200}],
    "second_makeshift_poison": ["second_damage_makeshift_poison_cig", {"cigarettes": 500000}]
}


@router.post("/increase", response_model=base.BaseResponse, description="Upgrade one of the available choices")
async def increase(param: Annotated[str | None, Query(description=f"""The field which is increased, one of following: {", ".join(PARAMS.keys())}""")],
                   payload: Dict = Depends(depends.get_payload),
                   session = Depends(db.get_session)):
    user_id = payload["user_id"]
    field, resource = PARAMS[param]
    resource_repo = resources_repository.ResourcesRepository(session)
    upgrades_repo = upgrades_repository.UpgradesRepository(session)
    if not await resource_repo.has_enough_resources(user_id, resource):
        return JSONResponse(content=base.BaseResponse(message="Not enough resources").model_dump(), status_code=status.HTTP_400_BAD_REQUEST)
    resource = {x: -y for x, y in resource.items()}
    await resource_repo.update_recources(user_id, resource)
    await upgrades_repo.upgrade(user_id, field)
    await session.commit()
    return JSONResponse(content=base.BaseResponse(message="Ok").model_dump())


@router.get("/levels", response_model=upgrades_prices.LevelResponse, description=f"Returns level of players upgrades in order {", ".join(PARAMS.keys())}")
async def get_levels(payload: Dict = Depends(depends.get_payload),
                     session = Depends(db.get_session)):
    user_id = payload["user_id"]
    upgrades_repo = upgrades_repository.UpgradesRepository(session)
    if not await upgrades_repo.check_table(user_id):
        await upgrades_repo.setup_table(user_id)
    res = await upgrades_repo.get_levels(user_id, list(x[0] for x in PARAMS.values()))
    res = list(map(str, res))
    return JSONResponse(content=upgrades_prices.LevelResponse(level=",".join(res)).model_dump(), status_code=status.HTTP_200_OK)


@router.get("/prices", response_model=upgrades_prices.UpgradesPricesResponse)
async def get_prices(payload: Dict = Depends(depends.get_payload),
                     session: AsyncSession = Depends(db.get_session)):
    params = {key: value[1] for key, value in PARAMS.items()}
    response = upgrades_prices.UpgradesPricesResponse(prices=json.dumps(params))
    return JSONResponse(content=response.model_dump(), status_code=status.HTTP_200_OK)
