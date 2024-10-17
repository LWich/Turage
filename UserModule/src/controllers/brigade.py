from fastapi import (APIRouter, Depends, Query, status)
from fastapi.responses import JSONResponse, FileResponse
from datetime import datetime
import repositories.brigades as brigades_repository
import repositories.resources as resource_repository
import repositories.user as user_repository
from typing import Annotated, Dict
from sqlalchemy.ext.asyncio.session import AsyncSession
import utils.depends as depends
from storage import db
import json
from config import MEDIA_PATH
from schemas import base, news, brigade
import os
from controllers.shod import router as shod_router

DATE_FMT = "%Y-%m-%d"
router = APIRouter(prefix="/brigade")
router.include_router(shod_router)
PROMOTER_ROLES = ["owner"]


@router.get('/news', response_model=base.BaseResponse, description='''Returns list of brigade's news in following format: [{"news": "Text", "date": "%Y-%m-%d"}, ...]''')
async def get_news(brigade_id: Annotated[int, Query(description="ID of the brigade")],
             start_date: Annotated[str, Query(description="Start date for news in format YYYY-mm-dd")] = None,
             session: AsyncSession = Depends(db.get_session),
             payload: Dict = Depends(depends.get_payload)):
    user_id = payload["user_id"]
    brigades_repo = brigades_repository.Brigades(session)
    res = await brigades_repo.get_news(brigade_id, start_date)
    result = list()
    for x, y in res:
        result.append({"news": x, "date": y.strftime(DATE_FMT)})
    return JSONResponse(content=base.BaseResponse(message=json.dumps(result)).model_dump(), status_code=status.HTTP_201_CREATED)


@router.post('/news', response_model=base.BaseResponse, description='''Add news to brigade in following format: {"news": "Text", "date": "%Y-%m-%d"}''')
async def get_news(brigade_id: Annotated[int, Query(description="ID of the brigade")],
             news: news.NewsRequest,
             session: AsyncSession = Depends(db.get_session),
             payload: Dict = Depends(depends.get_payload)):
    #кто угодно может добавлять новости
    brigades_repo = brigades_repository.Brigades(session)
    await brigades_repo.add_news(brigade_id, news.text, news.date)
    return JSONResponse(content=base.BaseResponse(message="OK").model_dump(), status_code=status.HTTP_200_OK)


@router.post('/', response_model=base.BaseResponse, description="Create a new brigade")
async def create_brigade(brigade_: brigade.BrigadeRequest,
                         payload: Dict = Depends(depends.get_payload),
                         session: AsyncSession = Depends(db.get_session)):
    user_id = payload["user_id"]
    resource_repo = resource_repository.ResourcesRepository(session)
    brigades_repo = brigades_repository.Brigades(session)
    brigade_id = await brigades_repo.get_brigade(user_id)
    if brigade_id != (None,):
        return JSONResponse(content=base.BaseResponse(message="User still in brigade").model_dump(), status_code=status.HTTP_400_BAD_REQUEST)
    if not await resource_repo.has_enough_resources(user_id, {"soap": 100}):
        return JSONResponse(content=base.BaseResponse(message="Not enough soap").model_dump(), status_code=status.HTTP_400_BAD_REQUEST)
    await resource_repo.update_recources(user_id, {"soap": -100})
    await brigades_repo.create_new(brigade_.name, brigade_.icon, brigade_.arms, brigade_.requirements)
    id, = await brigades_repo.get_by_name(brigade_.name, "id")
    await brigades_repo.user_join(id, user_id, "owner")
    await brigades_repo.add_news(id, f"Бригада {brigade_.name} была создана", datetime.now().strftime(DATE_FMT))
    return JSONResponse(content=base.BaseResponse(message=str(id)).model_dump(), status_code=status.HTTP_201_CREATED)


@router.get('/', response_model=base.BaseResponse, description="""Get list of existing brigades ib format [{"id": 1, "name": "", "max_members": 30, "members": 10, "icon": "icon.png", "arms": "arms.png", "requirements": "{}"}, ...]""")
async def get_brigades(brigade_id: Annotated[str, Query(description="ID of brigade getting information about, may be ommited to get all info")] = None,
                       session: AsyncSession = Depends(db.get_session)):
    brigades_repo = brigades_repository.Brigades(session)
    res = await brigades_repo.get_brigades()
    if brigade_id is None:
        resp = list()
        for x in res:
            resp.append({"id": x.id, "name": x.name, "max_members": x.max_members, "members": x.members, "icon": x.icon, "arms": x.arms, "requirements": x.requirements})
        return JSONResponse(content=base.BaseResponse(message=json.dumps(resp)).model_dump(), status_code=status.HTTP_200_OK)
    else:
        for x in res:
            if x.id == int(brigade_id):
                resp = {"id": x.id, "name": x.name, "max_members": x.max_members, "members": x.members, "icon": x.icon, "arms": x.arms, "requirements": x.requirements}
                return JSONResponse(content=base.BaseResponse(message=json.dumps(resp)).model_dump(), status_code=status.HTTP_200_OK)
        return JSONResponse(content=base.BaseResponse(message="No such brigade").model_dump(), status_code=status.HTTP_404_NOT_FOUND)


@router.delete('/', response_model=base.BaseResponse, description="Delete brigade")
async def delete_brigade(brigade_id: Annotated[int, Query(description="ID of the brigade")],
                         payload: Dict = Depends(depends.get_payload),
                         session: AsyncSession = Depends(db.get_session)):
    user_id = payload["user_id"]
    brigade_repo = brigades_repository.Brigades(session)
    users_role, = await brigade_repo.get_role(brigade_id, user_id)
    if users_role is None or users_role != "owner":
        return JSONResponse(content=base.BaseResponse(message="Can't delete this brigade").model_dump(), status_code=status.HTTP_403_FORBIDDEN)
    await brigade_repo.delete_brigade(brigade_id)
    return JSONResponse(content=base.BaseResponse(message="OK").model_dump(), status_code=status.HTTP_200_OK)


@router.get('/participants', response_model=base.BaseResponse, description="Returns participants list in format [first_usrID, second_usrID, ...]")
async def get_participants(brigade_id: Annotated[int, Query(description="ID of brigades which members need to be displayed")],
                            session: AsyncSession = Depends(db.get_session)):
    brigades_repo = brigades_repository.Brigades(session)
    res = await brigades_repo.get_members(brigade_id)
    result = list(x.user_id for x in res if x.role != "attendant")
    return JSONResponse(content=base.BaseResponse(message=json.dumps(result)).model_dump(), status_code=status.HTTP_200_OK)


@router.get('/talents', response_model=brigade.LevelsResponse)
async def get_talents(brigade_id: Annotated[str, Query(description="ID of brigade which talents are wanted")],
                      session: AsyncSession = Depends(db.get_session),
                      payload: Dict = Depends(depends.get_payload)):
    brigade_repo = brigades_repository.Brigades(session)
    res = await brigade_repo.get_levels(brigade_id)
    return JSONResponse(content=brigade.LevelsResponse(talent_a=min(res.talent_a, 60), talent_b=min(res.talent_b, 30), talent_c=min(res.talent_c, 30)).model_dump(), status_code=status.HTTP_200_OK)


@router.post('/talents', response_model=base.BaseResponse, description="Increase one of three existing talents")
async def pump_talents(brigade_id: Annotated[str, Query(description="ID of brigade which talents are wanted")],
                    talent: Annotated[str, Query(description="Which talent is increased, one of following: a, b or c")],
                    session: AsyncSession = Depends(db.get_session),
                    payload: Dict = Depends(depends.get_payload)):
    if talent not in ["a", "b", "c"]:
        return JSONResponse(content=base.BaseResponse(message="Invalid talent name").model_dump(), status_code=status.HTTP_400_BAD_REQUEST)
    user_id = payload["user_id"]
    user_repo = user_repository.UserRepository(session)
    resource_repo = resource_repository.ResourcesRepository(session)
    brigade_repo = brigades_repository.Brigades(session) 
    if talent == 'c' and not await resource_repo.has_enough_resources(user_id, {'soap': 10_000}):
        return JSONResponse(content=base.BaseResponse(message="Not enough soap").model_dump(), status_code=status.HTTP_400_BAD_REQUEST)
    elif talent in ['a', 'b'] and not await resource_repo.has_enough_resources(user_id, {"soap": 50}):
        return JSONResponse(content=base.BaseResponse(message="Not enough soap").model_dump(), status_code=status.HTTP_400_BAD_REQUEST)
    upgrades = await brigade_repo.get_levels(brigade_id)
    talent_num = getattr(upgrades, f"talent_{talent}")
    if talent_num >= 30:
        return JSONResponse(content=base.BaseResponse(message="It is max").model_dump(), status_code=status.HTTP_400_BAD_REQUEST) 
    members = await brigade_repo.get_members(brigade_id)
    if talent == 'a':
        await brigade_repo.change_max_members(brigade_id)
    elif talent == 'b':
        for id in members:
            await resource_repo.update_recources(id[0], {'max_energy': 1})
    elif talent == 'c':
        for id in members:
            await user_repo.plus_field(id[0], 'max_limit')
    if talent == 'c':
        await resource_repo.update_recources(user_id, {"soap": -10_000})
    else:
        await resource_repo.update_recources(user_id, {"soap": -50})
    await brigade_repo.upgrade(brigade_id, f"talent_{talent}")
    return JSONResponse(content=base.BaseResponse(message="OK").model_dump(), status_code=status.HTTP_200_OK)


@router.get('/promote', response_model=base.BaseResponse, description="Promote a user in brigade")
async def promote(brigade_id: Annotated[int, Query(description="ID of brigade which member's role is changed")],
                         user_id: Annotated[int, Query(description="ID of user whose role is changed")],
                         role: Annotated[str, Query(description="Role which is set to specified user")],
                         session: AsyncSession = Depends(db.get_session),
                         payload: Dict = Depends(depends.get_payload)):
    brigade_repo = brigades_repository.Brigades(session)
    promoter = payload["user_id"]
    promoters_role, = await brigade_repo.get_role(brigade_id, promoter)
    if promoters_role not in PROMOTER_ROLES:
        return JSONResponse(content=base.BaseResponse(message="Not enough rights to promote").model_dump(), status_code=status.HTTP_403_FORBIDDEN)
    if role == "owner" and promoters_role != "owner":
        return JSONResponse(content=base.BaseResponse(message="Only owner can promote to owner").model_dump(), status_code=status.HTTP_403_FORBIDDEN)
    await brigade_repo.update_role(brigade_id, user_id, role)
    if role == "owner":
        await brigade_repo.update_role(brigade_id, promoters_role, "member")
    return JSONResponse(content=base.BaseResponse(message="Successfully changed role").model_dump(), status_code=status.HTTP_200_OK)


@router.delete('/kick', description="Kicks user from brigade")
async def kick(brigade_id: Annotated[int, Query(description="ID of brigade from which user is kicked")],
               user_id: Annotated[int, Query(description="ID of user who is kicked")],
               payload: Dict = Depends(depends.get_payload),
               session: AsyncSession = Depends(db.get_session)):
    brigade_repo = brigades_repository.Brigades(session)
    users_repo = user_repository.UserRepository(session)
    promoter = payload["user_id"]
    promoters_role, = await brigade_repo.get_role(brigade_id, promoter)
    if promoters_role not in PROMOTER_ROLES:
        return JSONResponse(content=base.BaseResponse(message="Not enough rights to kick").model_dump(), status_code=status.HTTP_403_FORBIDDEN)
    await brigade_repo.kick_user(brigade_id, user_id)
    usr = await users_repo.select_user_by_id(user_id)
    await brigade_repo.add_news(brigade_id, f"{usr.first_name} {usr.last_name} был выгнан из бригады", datetime.now().strftime("%Y-%m-%d"))
    return JSONResponse(content=base.BaseResponse(message="Successfully deleted user").model_dump(), status_code=status.HTTP_200_OK)


@router.post("/reject", response_model=base.BaseResponse, description="Reject user, who is attending to brigade")
async def reject(user_id: Annotated[int, Query(description="ID of attendant")],
                 payload: Dict = Depends(depends.get_payload),
                 session: AsyncSession = Depends(db.get_session)):
    accepter = payload["user_id"]
    brigade_repo = brigades_repository.Brigades(session)
    brigade_id, = await brigade_repo.get_brigade(accepter)
    att_brigade_id, = await brigade_repo.get_brigade(user_id)
    if att_brigade_id is None:
        return JSONResponse(content=base.BaseResponse(message="User not in brigade").model_dump(), status_code=status.HTTP_400_BAD_REQUEST)
    if att_brigade_id != brigade_id:
        return JSONResponse(content=base.BaseResponse(message="Not enough rights to reject to this brigade").model_dump(), status_code=status.HTTP_403_FORBIDDEN)
    accepter_role, = await brigade_repo.get_role(brigade_id, accepter)
    if accepter_role not in PROMOTER_ROLES:
        return JSONResponse(content=base.BaseResponse(message="Not enough rights to reject to this brigade").model_dump(), status_code=status.HTTP_403_FORBIDDEN)
    await brigade_repo.kick_user(brigade_id, user_id)
    return JSONResponse(content=base.BaseResponse(message="OK").model_dump(), status_code=status.HTTP_200_OK)


@router.post("/accept", response_model=base.BaseResponse, description="Accept user, who is attending to brigade")
async def accept(user_id: Annotated[int, Query(description="ID of attendant")],
                 payload: Dict = Depends(depends.get_payload),
                 session: AsyncSession = Depends(db.get_session)):
    accepter = payload["user_id"]
    brigade_repo = brigades_repository.Brigades(session)
    users_repo = user_repository.UserRepository(session)
    brigade_id, = await brigade_repo.get_brigade(accepter)
    att_brigade_id, = await brigade_repo.get_brigade(user_id)
    if att_brigade_id is None:
        return JSONResponse(content=base.BaseResponse(message="User not in brigade").model_dump(), status_code=status.HTTP_400_BAD_REQUEST)
    if att_brigade_id != brigade_id:
        return JSONResponse(content=base.BaseResponse(message="Not enough rights to accept to this brigade").model_dump(), status_code=status.HTTP_403_FORBIDDEN)
    accepter_role, = await brigade_repo.get_role(brigade_id, accepter)
    if accepter_role not in PROMOTER_ROLES:
        return JSONResponse(content=base.BaseResponse(message="Not enough rights to accept to this brigade").model_dump(), status_code=status.HTTP_403_FORBIDDEN)
    res = await brigade_repo.get_brigade_info(brigade_id)
    if res.members == res.max_members:
        return JSONResponse(content=base.BaseResponse(message="Brigade is full").model_dump(), status_code=status.HTTP_403_FORBIDDEN)
    res = await brigade_repo.get_levels(brigade_id)
    await users_repo.plus_field(user_id, 'max_limit', res.talent_c)
    await resource_repository.update_recources(user_id, {'max_energy': res.talent_b})
    await brigade_repo.update_role(brigade_id, user_id, "member")
    await brigade_repo.add_member(brigade_id)
    usr = await users_repo.select_user_by_id(user_id)
    await brigade_repo.add_news(brigade_id, f"{usr.first_name} {usr.last_name} был принят в бригаду", datetime.now().strftime("%Y-%m-%d"))
    return JSONResponse(content=base.BaseResponse(message="OK").model_dump(), status_code=status.HTTP_200_OK)


@router.get("/accept", response_model=base.BaseResponse, description="Get all attendants to brigade")
async def get_attendants(brigade_id: Annotated[str, Query(description="ID of edited brigade")],
                         payload: Dict = Depends(depends.get_payload),
                         session: AsyncSession = Depends(db.get_session)):
    user_id = payload["user_id"]
    brigade_repo = brigades_repository.Brigades(session)
    res = await brigade_repo.get_attendants(brigade_id)
    return JSONResponse(content=base.BaseResponse(message=",".join([str(x.user_id) for x in res])).model_dump(), status_code=status.HTTP_200_OK)


@router.put("/edit", response_model=base.BaseResponse, description="Change some attributes of brigade")
async def edit(brigade_id: Annotated[str, Query(description="ID of edited brigade")],
               edit_form: brigade.EditRequest,
               payload: Dict = Depends(depends.get_payload),
               session: AsyncSession = Depends(db.get_session)):
    user_id = payload["user_id"]
    brigade_repo = brigades_repository.Brigades(session)
    role, = await brigade_repo.get_role(brigade_id, user_id)
    if role not in PROMOTER_ROLES:
        return JSONResponse(content=base.BaseResponse(message="Not enough rights to edit this brigade").model_dump(), status_code=status.HTTP_403_FORBIDDEN)
    name, icon, arms = edit_form.name, edit_form.icon, edit_form.arms
    if name != "":
        await brigade_repo.change_name(brigade_id, name)
        await brigade_repo.add_news(brigade_id, "Обновлено название бригады", datetime.now().strftime("%Y-%m-%d"))
    if icon != "":
        await brigade_repo.change_icon(brigade_id, icon)
        await brigade_repo.add_news(brigade_id, "Обновлен логотип бригады", datetime.now().strftime("%Y-%m-%d"))
    if arms != "":
        await brigade_repo.change_arms(brigade_id, arms)
        await brigade_repo.add_news(brigade_id, "Обновлен герб бригады", datetime.now().strftime("%Y-%m-%d"))
    return JSONResponse(content=base.BaseResponse(message="OK").model_dump(), status_code=status.HTTP_201_CREATED)


@router.get("/arms/{file}", description="Returns the arms image")
async def get_arms_image(file: str):
    arms_path = os.path.join(MEDIA_PATH, "arms")
    if file not in os.listdir(arms_path):
        return JSONResponse(content=base.BaseResponse(message="No such file").model_dump(), status_code=status.HTTP_400_BAD_REQUEST)
    return FileResponse(path=os.path.join(arms_path, file), filename=f"{file}", status_code=status.HTTP_200_OK)


@router.get("/icon/{file}", description="Returns the icon image")
async def get_icon_image(file: str):
    icon_path = os.path.join(MEDIA_PATH, "icon")
    if file not in os.listdir(icon_path):
        return JSONResponse(content=base.BaseResponse(message="No such file").model_dump(), status_code=status.HTTP_400_BAD_REQUEST)
    return FileResponse(path=os.path.join(icon_path, file), filename=f"{file}", status_code=status.HTTP_200_OK)