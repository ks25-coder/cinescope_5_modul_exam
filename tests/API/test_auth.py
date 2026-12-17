import allure
import datetime
import pytest
import requests
from models.base_models import RegisterUserResponse, TestUser, LoginUser
from clients.api_manager import ApiManager
from constants.roles import Roles
from pytest_check import check

@pytest.mark.api
@allure.title("Тест регистрации пользователя с помощью Mock")
@allure.severity(allure.severity_level.MINOR)
@allure.label("qa_name", "Ivan Petrovich")
def test_register_user_mock(api_manager: ApiManager, test_user: TestUser, mocker):
    with allure.step(" Мокаем метод register_user в auth_api"):
        mock_response = RegisterUserResponse(  # Фиктивный ответ
            id="id",
            email="email@email.com",
            fullName="fullName",
            verified=True,
            banned=False,
            roles=[Roles.SUPER_ADMIN],
            createdAt=str(datetime.datetime.now())
        )

        mocker.patch.object(
            api_manager.auth_api,  # Объект, который нужно замокать
            'register_user',  # Метод, который нужно замокать
            return_value=mock_response  # Фиктивный ответ
        )

    with allure.step("Вызываем метод, который должен быть замокан"):
        register_user_response = api_manager.auth_api.register_user(test_user)

    with allure.step("Проверяем, что ответ соответствует ожидаемому"):
        with allure.step("Проверка поля персональных данных"):  # обратите внимание на вложенность allure.step
            with check:
                # Строка ниже выдаст исклющение и но выполнение теста продолжится
                check.equal(register_user_response.fullName,
                    mock_response.fullName,
                    "НЕСОВПАДЕНИЕ fullName"
                )

        with allure.step("Проверка поля banned"):
            with check("Проверка поля banned"):  # можно использовать вместо allure.step
                check.equal(register_user_response.banned, mock_response.banned)


@pytest.mark.api
class TestAuth:
    @allure.title("Тест регистрации пользователя")
    def test_register_user(self, api_manager, test_user):
        # Отправляем запрос на регистрацию нового пользователя
        response = api_manager.auth_api.register_user(test_user)

        # Преобразуем JSON-ответ в модель Pydantic
        registered_user = RegisterUserResponse(**response.json())

        # Проверяем, что сервер вернул email, который мы передавали
        assert registered_user.email == test_user.email

        # Проверяем, что ID существует и не пустой
        assert registered_user.id

        # Проверяем, что имя пользователя сохранилось правильно
        assert registered_user.fullName == test_user.fullName

        # Проверяем, что пользователю присвоена правильная роль
        assert registered_user.roles == test_user.roles

    @allure.title("Тест авторизации пользователя")
    def test_login_user(self, api_manager, registered_user):
        login_data = LoginUser(
            email=registered_user["email"],
            password=registered_user["password"]
        )
        response = api_manager.auth_api.login_user(login_data)

        assert response.status_code == 200
        response_data = response.json()
        assert response_data.get("accessToken")
        assert response_data["user"]["email"] == registered_user["email"]

    @allure.title("Тест обработки таймаута при регистрации пользователя")
    def test_register_timeout(self, api_manager, test_user):
        with pytest.raises(requests.exceptions.Timeout):
            api_manager.auth_api.register_user(test_user, timeout=0.001)

    @allure.title("Тест авторизации и получения данных текущего пользователя")
    def test_login(self, api_manager, registered_user):
        api_manager.auth_api.authenticate(
            (registered_user["email"], registered_user["password"])
        )
        with allure.step("Получаем информацию о текущем пользователе"):
            user_response = api_manager.auth_api.get_current_user()

        with allure.step("Проверяем успешный ответ сервера"):
            assert user_response.status_code == 200

        with allure.step("Проверяем email авторизованного пользователя"):
            assert user_response.json()["email"] == registered_user["email"]

    @allure.title("Тест выхода пользователя из аккаунта")
    def test_logout(self, api_manager, registered_user):
        with allure.step("Авторизуем пользователя"):
            api_manager.auth_api.authenticate(
                (registered_user["email"], registered_user["password"])
            )

        with allure.step("Выполняем выход из аккаунта"):
            logout_response = api_manager.auth_api.logout_user()

        with allure.step("Проверяем успешный выход"):
            assert logout_response.status_code == 200

