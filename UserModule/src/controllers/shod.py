from fastapi import APIRouter, Query, Depends, status, HTTPException
from fastapi.responses import JSONResponse
from typing import Annotated, Dict
from datetime import datetime
import utils.depends as depends
from storage import db
from sqlalchemy.ext.asyncio.session import AsyncSession
import repositories.shod as shod_repository
import repositories.user as user_repository
import repositories.brigades as brigades_repository
import repositories.resources as resources_repository
import schemas.shodnyak as shod_schema
import schemas.base as base
import json

router = APIRouter(prefix="/shod")

@router.get("/tasks", response_model=shod_schema.TasksResponse, description="Get brigade's task")
async def get_tasks(brigade_id: Annotated[int, Query(description="ID of brigade")],
                    session: AsyncSession = Depends(db.get_session)):
    shod_repo = shod_repository.ShodnyakRepository(session)
    user_repo = user_repository.UserRepository(session)
    res = await shod_repo.get_brigades_tasks(brigade_id)
    ls = list()
    for x in res.fetchall():
        if x.user_id is None:
            image = None
        else:
            image = await user_repo.select_image(x.user_id)
        ls.append({'id': x.id, 'award': x.award, 'description': x.description, 'cost': x.cost, 'user_id': x.user_id, 'done': x.done, 'image': image})
    if len(ls) == 0:
        await shod_repo.add_to_shodnyak(brigade_id)
    else:
        return JSONResponse(content=shod_schema.TasksResponse(tasks=json.dumps(ls)).model_dump(), status_code=status.HTTP_200_OK)
    res = await shod_repo.get_brigades_tasks(brigade_id)
    ls = list()
    for x in res.fetchall():
        ls.append({'id': x.id, 'award': x.award, 'description': x.description, 'cost': x.cost, 'user_id': x.user_id, 'done': x.done})
    await session.commit()
    return JSONResponse(content=shod_schema.TasksResponse(tasks=json.dumps(ls)).model_dump(), status_code=status.HTTP_200_OK)


@router.post("/tasks", response_model=base.BaseResponse, description="User takes the task")
async def take_task(brigade_id: Annotated[int, Query(description="ID of brigade")],
                    task_id: Annotated[int, Query(description="ID of the task")],
                    payload: Dict = Depends(depends.get_payload),
                    session: AsyncSession = Depends(db.get_session)):
    user_id = payload["user_id"]
    #update resources
    shod_repo = shod_repository.ShodnyakRepository(session)
    brigades_repo = brigades_repository.Brigades(session)
    role, = await brigades_repo.get_role(brigade_id, user_id)
    if role is None:
        return JSONResponse(content=base.BaseResponse(message="User not in this brigade").model_dump(), status_code=status.HTTP_403_FORBIDDEN)
    task = await shod_repo.check_task(brigade_id, task_id)
    if task is None:
        return JSONResponse(content=base.BaseResponse(message="Brigade was not connected to tasks, try calling GET first").model_dump(), status_code=status.HTTP_404_NOT_FOUND)
    if task[0]:
        return JSONResponse(content=base.BaseResponse(message="Task was already done").model_dump(), status_code=status.HTTP_409_CONFLICT)
    await shod_repo.take_task(brigade_id, task_id, user_id)
    await session.commit()
    return JSONResponse(content=base.BaseResponse(message="OK").model_dump(), status_code=status.HTTP_200_OK)


@router.post("/finish_task", response_model=base.BaseResponse, description="Marks the task as finished")
async def mark_finished(brigade_id: Annotated[int, Query(description="ID of brigade")],
                    task_id: Annotated[int, Query(description="ID of the task")],
                    payload: Dict = Depends(depends.get_payload),
                    session: AsyncSession = Depends(db.get_session)):
    shod_repo = shod_repository.ShodnyakRepository(session)
    res = await shod_repo.get_status()
    if res.awards_gathering == True:
        return JSONResponse(content=base.BaseResponse(message="Too late for completing tasks").model_dump(), status_code=status.HTTP_403_FORBIDDEN)
    await shod_repo.done_task(brigade_id, task_id)
    await session.commit()
    return JSONResponse(content=base.BaseResponse(message="OK").model_dump(), status_code=status.HTTP_200_OK)


@router.get("/top")
async def get_top(session: AsyncSession = Depends(db.get_session)):
    shod_repo = shod_repository.ShodnyakRepository(session)
    brigade_repo = brigades_repository.Brigades(session)
    res = await shod_repo.get_top()
    ans = list()
    for i, x in enumerate(res):
        id = x.brigade_id
        total_cost = x.sorted_column
        info = await brigade_repo.get_brigade_info(id)
        ans.append({"place": i+1, "name": info.name, "total": total_cost, "icon": info.icon})
    return JSONResponse(content=json.dumps(ans), status_code=status.HTTP_200_OK)


@router.get("/status", response_model=shod_schema.StatusResponse, description="Returns status of the event")
async def get_status(payload: Dict = Depends(depends.get_payload), session: AsyncSession = Depends(db.get_session)):
    user_id = payload["user_id"]
    shod_repo = shod_repository.ShodnyakRepository(session)
    user_repo = user_repository.UserRepository(session)
    user = await user_repo.select_user_by_id(user_id)
    res = await shod_repo.get_status()
    if (datetime.now() - res.start_date).days % 7 == 0:
        awards_gathering = True 
    else:
        awards_gathering = False
    if res.awards_gathering != awards_gathering:
        await shod_repo.upd_gathering_awards(awards_gathering)
        await session.commit()
    return JSONResponse(content=shod_schema.StatusResponse(start_date=res.start_date.strftime("%Y-%m-%d %H:%M:%S"),
                                                           awards_gathering=awards_gathering,
                                                           take_shod_reward=user.take_shod_reward).model_dump(), status_code=status.HTTP_200_OK)

awards = {
    1: {'soap': 1000, 'knife': 1_000_000, 'poison': 1_000_000, 'makeshift': 1_000_000},
    2: {'soap': 750, 'knife': 750_000, 'poison': 750_000, 'makeshift': 750_000},
    3: {'soap': 500, 'knife': 500_000, 'poison': 500_000, 'makeshift': 750_000},
    4: {'soap': 0, 'knife': 200_000, 'poison': 200_000, 'makeshift': 200_000},
}

@router.post("/rewards", response_model=shod_schema.RewardResponse, description="Issue reward by top")
async def issue_reward(brigade_id: Annotated[int, Query(description="ID of the brigade")],
                       payload: Dict = Depends(depends.get_payload),
                       session: AsyncSession = Depends(db.get_session)):
    user_id = payload['user_id']

    shod_repo = shod_repository.ShodnyakRepository(session)
    brigade_repo = brigades_repository.Brigades(session)
    resources_repo = resources_repository.ResourcesRepository(session)
    user_repo = user_repository.UserRepository()

    shod_top = await shod_repo.get_top()
    status_obj = await shod_repo.get_status()
    brigade, = await brigade_repo.get_brigade(user_id)

    if not brigade:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User is not in brigade")

    if brigade != brigade_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User not in this brigade")
    
    if not status_obj.awards_gathering:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="It is too early")

    await user_repo.update(user_id, {'take_shod_reward': True})

    place = 0
    for i, obj in enumerate(shod_top):
        if obj.brigade_id == brigade_id:
            if (i + 1) > 3:
                place = 4
            else:
                place = i + 1
            break
    
    await resources_repo.update_recources(user_id, awards[place])
    await session.commit()

    return JSONResponse(content=shod_schema.RewardResponse(**awards[place]).model_dump(),
                        status_code=status.HTTP_200_OK)
    