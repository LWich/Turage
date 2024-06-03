from fastapi import (APIRouter, Depends)
from datetime import datetime
from repositories


router = APIRouter(prefix="/brigade")


@router.get('/news')
def get_news():
    pass


@router.get('/participants')
def get_participants():
    pass


@router.get('/talents')
def get_talents():
    pass


@router.get('/management')
def get_management():
    pass