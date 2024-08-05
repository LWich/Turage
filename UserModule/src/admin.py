from models import items, poker, katala, user, users_and_items, resources, common, commons_user, boss, quest
from sqladmin import ModelView
from models.upgrades import Upgrades
from models.rewards import Reward
import config
from sqladmin.authentication import AuthenticationBackend
import jwt
from starlette.exceptions import HTTPException
from starlette.requests import Request
from starlette.responses import  RedirectResponse, Response
from sqladmin.authentication import login_required
from sqladmin import Admin



class PrisonsDayAdmin(Admin):
    @login_required
    async def edit(self, request: Request) -> Response:
        """Edit model endpoint."""

        await self._edit(request)

        identity = request.path_params["identity"]
        model_view = self._find_model_view(identity)
        
        model = await model_view.get_object_for_edit(request)
        if not model:
            raise HTTPException(status_code=404)

        Form = await model_view.scaffold_form()
        context = {
            "obj": model,
            "model_view": model_view,
            "form": Form(obj=model, data=self._normalize_wtform_data(model)),
        }

        if request.method == "GET":
            return await self.templates.TemplateResponse(
                request, model_view.edit_template, context
            )

        form_data = await self._handle_form_data(request, model)
        form = Form(form_data)
        if not form.validate():
            context["form"] = form
            return await self.templates.TemplateResponse(
                request, model_view.edit_template, context, status_code=400
            )

        form_data_dict = self._denormalize_wtform_data(form.data, model)
        try:
            if model_view.save_as and form_data.get("save") == "Save as new":
                obj = await model_view.insert_model(request, form_data_dict)
            else:
                if form_data.get("image") and not isinstance(form_data_dict['image'], str) and form_data_dict['image'].filename == model.image.__str__().replace('media/', ''):
                    del form_data_dict["image"]
                if form_data.get("image_2") and form_data_dict['image_2'].filename == model.image_2.__str__().replace('media/', ''):
                    del form_data_dict["image_2"]
                if form_data.get("image_3") and form_data_dict['image_3'].filename == model.image_3.__str__().replace('media/', ''):
                    del form_data_dict["image_3"]
                if form_data.get("image_4") and form_data_dict['image_4'].filename == model.image_4.__str__().replace('media/', ''):
                    del form_data_dict["image_4"]
                if form_data.get("background") and form_data_dict['background'].filename == model.background.__str__().replace('media/', ''):
                    del form_data_dict["background"]
                obj = await model_view.update_model(
                    request, pk=request.path_params["pk"], data=form_data_dict
                )
        except Exception as e:
            context["error"] = str(e)
            return await self.templates.TemplateResponse(
                request, model_view.edit_template, context, status_code=400
            )

        url = self.get_save_redirect_url(
            request=request,
            form=form_data,
            obj=obj,
            model_view=model_view,
        )
        return RedirectResponse(url=url, status_code=302)


class QuestView(ModelView, model=quest.Quest):
    column_list = [quest.Quest.id, 
                   quest.Quest.date,
                   quest.Quest.name,
                   quest.Quest.type]


class RewardView(ModelView, model=Reward):
    can_delete = False 
    can_create = False
    column_list = [Reward.soap,
                   Reward.damage]


class UpgradesView(ModelView, model=Upgrades):
    can_delete = False 

    form_include_pk = True
    
    column_list = [
        Upgrades.user_id,
        Upgrades.boss_krit_rub,
        Upgrades.boss_krit_2rub,
        Upgrades.boss_krit_3rub,
        Upgrades.boss_time_soap,
        Upgrades.boss_time_2soap,
        Upgrades.damage_knife_sugar,
        Upgrades.damage_knife_2sugar,
        Upgrades.damage_makeshift_paper,
        Upgrades.damage_makeshift_2paper,
        Upgrades.damage_poison_cig,
        Upgrades.damage_poison_2cig,
        Upgrades.damage_poison_3cig,
        Upgrades.energy_milk,
        Upgrades.energy_2milk,
        Upgrades.energy_3milk,
        Upgrades.second_energy,
        Upgrades.second_knife,
        Upgrades.second_makeshift,
        Upgrades.second_makeshift_poison,
        Upgrades.second_poison,
        Upgrades.second_time
    ]

class UserView(ModelView, model=user.User):
    form_include_pk = True

    column_sortable_list = [user.User.id]
    column_searchable_list = [user.User.first_name, user.User.last_name, user.User.id]

    column_list = [user.User.id, 
                   user.User.first_name,
                   user.User.last_name,
                   user.User.image,
                   user.User.has_zapret,
                   user.User.max_limit,
                   user.User.quest,
                   user.User.take_zapret,
                   user.User.take_crow,
                   user.User.zapret_type,
                   user.User.knife_damage,
                   user.User.makeshift_damage,
                   user.User.poison_damage,
                   user.User.total_damage,
                   user.User.interaction,
                   user.User.talants,
                   user.User.yard_rewards,
                   user.User.total_spend_energy,
                   user.User.krisha]


class BossView(ModelView, model=boss.Boss):
    column_list = [boss.Boss.id, 
                   boss.Boss.type,
                   boss.Boss.name,
                   boss.Boss.image, 
                   boss.Boss.authority,
                   boss.Boss.health,
                   boss.Boss.cigarettes,
                   boss.Boss.item_id,
                   boss.Boss.keys,
                   boss.Boss.knife,
                   boss.Boss.knife_2,
                   boss.Boss.knife_3,
                   boss.Boss.makeshift,
                   boss.Boss.makeshift_2,
                   boss.Boss.makeshift_3,
                   boss.Boss.poison,
                   boss.Boss.poison_2,
                   boss.Boss.poison_3,
                   boss.Boss.sugar,
                   boss.Boss.time,
                   boss.Boss.toilet_paper,
                   boss.Boss.authority_2,
                   boss.Boss.authority_3,
                   boss.Boss.sugar_2,
                   boss.Boss.sugar_3,
                   boss.Boss.cigarettes_2,
                   boss.Boss.cigarettes_3,
                   boss.Boss.item_id_2,
                   boss.Boss.item_id_3]


class ResourcesView(ModelView, model=resources.Resources):
    name_plural = "Resources"
    form_include_pk = True
    column_list = [resources.Resources.id, 
                   resources.Resources.user_id,
                   resources.Resources.energy,
                   resources.Resources.poison,
                   resources.Resources.makeshift,
                   resources.Resources.knife,
                   resources.Resources.strength,
                   resources.Resources.cigarettes,
                   resources.Resources.authority,
                   resources.Resources.rubles,
                   resources.Resources.match,
                   resources.Resources.sugar,
                   resources.Resources.condensed_milk,
                   resources.Resources.soap,
                   resources.Resources.toilet_paper,
                   resources.Resources.tickets,
                   resources.Resources.chips,
                   resources.Resources.max_energy]


class ItemsView(ModelView, model=items.Items):
    name_plural = "Items"
    column_list = [items.Items.id,
                   items.Items.cost,
                   items.Items.damage,
                   items.Items.energy,
                   items.Items.name,
                   items.Items.type,
                   items.Items.time,
                   items.Items.max_count,
                   items.Items.acquire_method]


class UsersItemsView(ModelView, model=users_and_items.users_and_items):
    name = "Users and items"
    name_plural = name
    column_list = [users_and_items.users_and_items.id,
                   users_and_items.users_and_items.user_id,
                   users_and_items.users_and_items.item_id,
                   users_and_items.users_and_items.active]


class PokerView(ModelView, model=poker.Poker):
    name_plural = "Poker"
    column_list = [poker.Poker.user_id,
                   poker.Poker.games_total,
                   poker.Poker.level,
                   poker.Poker.games_today,
                   poker.Poker.current_day,
                   poker.Poker.cards,
                   poker.Poker.changes,
                   poker.Poker.in_process]


class KatalaView(ModelView, model=katala.Katala):
    name_plural = "Katala"
    column_list = [katala.Katala.user_id,
                   katala.Katala.games,
                   katala.Katala.level,
                   katala.Katala.last_game,
                   katala.Katala.cards,
                   katala.Katala.changes,
                   katala.Katala.in_process]


class CommonView(ModelView, model=common.Common):
    can_delete = False 
    can_create = False
    column_list = [common.Common.id,
                   common.Common.price,
                   common.Common.energy,
                   common.Common.poison,
                   common.Common.cigarettes,
                   common.Common.makeshift,
                   common.Common.knife,
                   common.Common.strength,
                   common.Common.rubles,
                   common.Common.condensed_milk,
                   common.Common.toilet_paper,
                   common.Common.chips]


class UsersCommonView(ModelView, model=commons_user.CommonsUser):
    name_plural = "Users commons"
    name = name_plural
    form_include_pk = True
    column_list = [commons_user.CommonsUser.id,
                   commons_user.CommonsUser.common_id,
                   commons_user.CommonsUser.days,
                   commons_user.CommonsUser.user_id,
                   commons_user.CommonsUser.take_date]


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