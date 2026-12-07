import hashlib
from flask import Flask, jsonify, request
from flask.views import MethodView
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session as SQLAlchemySession

from db import Session, User, Advertisement
from errors import HttpError
from schema import CreateUserSchema, UpdateUserSchema, CreateAdSchema, UpdateAdSchema, validate

app = Flask('ads_api')


@app.errorhandler(HttpError)
def error_handler(error):
    response = jsonify({"status": "error", "message": error.message})
    response.status_code = error.status_code
    return response


def hash_password(password: str) -> str:
    return hashlib.md5(password.encode()).hexdigest()


# noinspection PyMethodMayBeStatic
class UserView(MethodView):

    # noinspection PyTypeChecker
    def get_user_or_404(self, session: SQLAlchemySession, user_id: int) -> User:
        user = session.get(User, user_id)
        if user is None:
            raise HttpError(404, "Пользователь не найден")
        return user

    def get(self, user_id: int):
        with Session() as session:
            user = self.get_user_or_404(session, user_id)
            return jsonify(user.dict)

    def post(self):
        json_data = validate(CreateUserSchema, request.json)
        json_data["password"] = hash_password(json_data["password"])

        with Session() as session:
            user = User(**json_data)
            session.add(user)
            try:
                session.commit()
            except IntegrityError:
                raise HttpError(409, "Пользователь с таким email уже существует")
            return jsonify(user.dict)

    def patch(self, user_id: int):
        json_data = validate(UpdateUserSchema, request.json)
        if "password" in json_data:
            json_data["password"] = hash_password(json_data["password"])

        with Session() as session:
            user = self.get_user_or_404(session, user_id)

            for field, value in json_data.items():
                setattr(user, field, value)

            session.add(user)
            try:
                session.commit()
            except IntegrityError:
                raise HttpError(409, "Email уже занят другим пользователем")
            return jsonify(user.dict)

    def delete(self, user_id: int):
        with Session() as session:
            user = self.get_user_or_404(session, user_id)

            session.delete(user)
            session.commit()
            return jsonify({"status": "Пользователь успешно удален"})


# noinspection PyMethodMayBeStatic
class AdvertisementView(MethodView):

    # noinspection PyTypeChecker
    def get_ad_or_404(self, session: SQLAlchemySession, ad_id: int) -> Advertisement:
        ad = session.get(Advertisement, ad_id)
        if ad is None:
            raise HttpError(404, "Объявление не найдено")
        return ad

    def get_current_user_id(self) -> int:
        user_id = request.headers.get("user-id")
        if not user_id:
            raise HttpError(401, "Вы не авторизованы (не передан заголовок user-id)")
        return int(user_id)

    def check_owner(self, ad: Advertisement, user_id: int):
        if ad.owner_id != user_id:
            raise HttpError(403, "У вас нет прав на изменение этого объявления")

    def get(self, ad_id: int):
        with Session() as session:
            ad = self.get_ad_or_404(session, ad_id)
            return jsonify(ad.dict)

    # noinspection PyTypeChecker
    def post(self):
        user_id = self.get_current_user_id()
        json_data = validate(CreateAdSchema, request.json)
        json_data["owner_id"] = user_id

        with Session() as session:
            user = session.get(User, user_id)
            if not user:
                raise HttpError(401, "Авторизованный пользователь не найден в БД")

            ad = Advertisement(**json_data)
            session.add(ad)
            session.commit()
            return jsonify(ad.dict)

    def patch(self, ad_id: int):
        user_id = self.get_current_user_id()
        json_data = validate(UpdateAdSchema, request.json)

        with Session() as session:
            ad = self.get_ad_or_404(session, ad_id)
            self.check_owner(ad, user_id)

            for field, value in json_data.items():
                setattr(ad, field, value)

            session.add(ad)
            session.commit()
            return jsonify(ad.dict)

    def delete(self, ad_id: int):
        user_id = self.get_current_user_id()
        with Session() as session:
            ad = self.get_ad_or_404(session, ad_id)
            self.check_owner(ad, user_id)

            session.delete(ad)
            session.commit()
            return jsonify({"status": "Объявление успешно удалено"})


user_view = UserView.as_view('user_view')
ad_view = AdvertisementView.as_view('ad_view')

app.add_url_rule('/api/v1/users/', view_func=user_view, methods=['POST'])
app.add_url_rule('/api/v1/users/<int:user_id>/', view_func=user_view, methods=['GET', 'PATCH', 'DELETE'])

app.add_url_rule('/api/v1/advertisements/', view_func=ad_view, methods=['POST'])
app.add_url_rule('/api/v1/advertisements/<int:ad_id>/', view_func=ad_view, methods=['GET', 'PATCH', 'DELETE'])

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000)
