from models import items, poker, katala, user, users_and_items, resources, common, commons_user
from sqladmin import ModelView
import config
from sqladmin.authentication import AuthenticationBackend
import jwt


class UserView(ModelView, model=user.User):
    pass


class ResourcesView(ModelView, model=resources.Resources):
    name_plural = "Resources"


class ItemsView(ModelView, model=items.Items):
    name_plural = "Items"


class UsersItemsView(ModelView, model=users_and_items.users_and_items):
    name = "Users and items"
    name_plural = name


class PokerView(ModelView, model=poker.Poker):
    name_plural = "Poker"


class KatalaView(ModelView, model=katala.Katala):
    name_plural = "Katala"


class CommonView(ModelView, model=common.Common):
    pass


class UsersCommonView(ModelView, model=commons_user.CommonsUser):
    name_plural = "Users commons"
    name = name_plural


class AdminAuth(AuthenticationBackend):
    async def login(self, request) -> bool:
        form = await request.form()
        username, password = form["username"], form["password"]
        if username != config.root_username or password != config.root_password:
            return False
        token = jwt.encode({"username": username, "password": password}, config.SECRET_KEY)
        request.session.update({"token": token})
        return True

    async def logout(self, request) -> bool:
        # Usually you'd want to just clear the session
        request.session.clear()
        return True

    async def authenticate(self, request) -> bool:
        token = request.session.get("token")
        if not token:
            return False
        payload = jwt.decode(token, config.SECRET_KEY, algorithms='HS256')
        username, password = payload["username"], payload["password"]
        if username != config.root_username or password != config.root_password:
            return False
        return True