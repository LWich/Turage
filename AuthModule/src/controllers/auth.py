import aiohttp
from datetime import datetime

from sqlalchemy.ext.asyncio.session import AsyncSession

from fastapi import ( APIRouter, Depends, Request, Response )
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

import config
import utils.token as token
import lib.vk as vk
import storage.db as db
import services.auth as auth_service
import services.users as users
import utils.depends as depends
import storage.repository as repository


router = APIRouter(
    prefix='/auth'
)

templates = Jinja2Templates(directory="src/templates")


# TODO fix refresh token
@router.get('/refresh')
async def refresh_tokens(refresh_token: str=Depends(depends.get_refresh_token),
                         payload: dict=Depends(depends.get_payload),
                         session: AsyncSession=Depends(db.get_session)):
    """
    Refresh JWT token and Refresh Token
    """
    user_id = payload['user_id']
    vk_token = payload['vk_token']
    service = auth_service.AuthService(session)  
    [access_token, refresh_token, expires_in] = await service \
        .update_tokens_pair(user_id, refresh_token, vk_token)
    await session.commit()
    response = Response()
    response.set_cookie('access_token', access_token, secure=True, httponly=True)
    response.set_cookie('refresh_token', refresh_token, secure=True)
    response.set_cookie('expires_in', expires_in, secure=True)
    return response
    

@router.get('/callback')
async def callback(code: str, 
                   client: aiohttp.ClientSession=Depends(depends.client_session),
                   session: AsyncSession=Depends(db.get_session)):
    """
    Make callback request to VK API
    """
    endpoint = vk.VKEndpoint(client)
    json = await endpoint.get_access_token(code)
    access_token = json['access_token']
    user_id = json['user_id']
    profile = await endpoint.get_profile_info(access_token)
    profile = profile['response']
    service = users.UsersService(client)
    await service.create_user(user_id, 
                              profile['first_name'],
                              profile['last_name'], 
                              profile['photo_200'])
    service = auth_service.AuthService(session)    
    [access_token, refresh_token, expires_in] = await service.save_tokens(user_id, access_token)   
    await service.update_refresh_token(user_id, refresh_token, expires_in) 
    await session.commit()
    response = RedirectResponse(config.SUCCESS_REDIRECT_URL)
    response.set_cookie('access_token', access_token, secure=True, httponly=True)
    response.set_cookie('refresh_token', refresh_token, secure=True)
    response.set_cookie('expires_in', expires_in, secure=True)
    return response


@router.get('/success')
async def get_page(request: Request):
    return templates.TemplateResponse(
        request=request, name="success.html"
    )
        