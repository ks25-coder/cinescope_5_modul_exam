import logging
import pytest
import allure
from pydantic import ValidationError
from models.base_models import RegisterUserResponse, TestUser, GetUserResponse
from constants.roles import Roles
from utils.data_generator import DataGenerator


logger = logging.getLogger(__name__)


@allure.feature("Пользователи")
class TestUserTests:

    @allure.title("Создание пользователя")
    @allure.description("Проверка создания пользователя и структуры ответа сервера.")
    def test_create_user(self, super_admin, creation_user_data):
        with allure.step("Создать пользователя"):
            response = super_admin.api.user_api.create_user(creation_user_data).json()
            user = RegisterUserResponse(**response)

        try:
            with allure.step("Проверить структуру и данные пользователя"):
                assert user.id != "", "ID должен быть не пустым"
                assert user.email == creation_user_data.email
                assert user.fullName == creation_user_data.fullName
                assert user.roles == creation_user_data.roles
                assert user.verified is True
        finally:
            super_admin.api.user_api.delete_user(user.id)

    @allure.title("Получение пользователя по ID и email")
    @allure.description("Проверка получения одного пользователя по разным локаторам")
    def test_get_user_by_locator(self, super_admin, creation_user_data):
        with allure.step("Создать пользователя"):
            created_user_response = super_admin.api.user_api.create_user(creation_user_data).json()
            created_user = RegisterUserResponse(**created_user_response)

        try:
            with allure.step("Получить пользователя по ID"):
                response_by_id = super_admin.api.user_api.get_user(created_user.id).json()

            with allure.step("Получить пользователя по email"):
                response_by_email = super_admin.api.user_api.get_user(creation_user_data.email).json()

            with allure.step("Сравнить ответы"):
                assert response_by_id == response_by_email

            with allure.step("Проверить структуру ответа"):
                user = GetUserResponse(**response_by_id)
                assert user.id != ""
                assert user.email == creation_user_data.email
                assert user.fullName == creation_user_data.fullName
                assert user.roles == creation_user_data.roles
                assert user.verified is True
        finally:
            super_admin.api.user_api.delete_user(created_user.id)

    @pytest.mark.slow
    @allure.title("Получение пользователя с ролью USER")
    @allure.description("Проверка запрета доступа к получению пользователя для обычного пользователя")
    def test_get_user_by_email_common_user(self, common_user):
        with allure.step("Попытаться получить пользователя по email"):
            common_user.api.user_api.get_user(
                common_user.email,
                expected_status=403
            )

    @allure.title("Проверка фикстуры test_user")
    @allure.description("Вывод данных пользователя из фикстуры в лог")
    def test_check_test_user(self, test_user):
        with allure.step("Записать данные пользователя в лог"):
            logger.info("Тестовый пользователь: %s", test_user.email)


    @allure.title("Проверка роли администратора")
    @allure.description("Проверка наличия роли ADMIN у пользователя.")
    def test_admin_auth(self, admin):
        with allure.step("Проверяем наличие роли ADMIN у пользователя"):
            assert admin.roles == [Roles.ADMIN.value]


@pytest.mark.slow
@allure.feature("Пользователи")
class TestDeleteUsers:

    @allure.title("Удаление нескольких пользователей")
    @allure.description("Проверка создания, удаления и отсутствия пользователей после удаления")
    def test_delete_users(self, super_admin):
        user_ids = []

        with allure.step("Создать трех пользователей"):
            for _ in range(3):
                password = DataGenerator.generate_random_password()

                user_data = TestUser(
                    email=DataGenerator.generate_random_email(),
                    fullName=DataGenerator.generate_random_name(),
                    password=password,
                    passwordRepeat=password,
                    roles=[Roles.USER]
                )

                response = super_admin.api.auth_api.register_user(user_data).json()
                created_user = RegisterUserResponse(**response)

                user_ids.append(created_user.id)

        with allure.step("Удалить созданных пользователей"):
            for user_id in user_ids:
                super_admin.api.user_api.delete_user(user_id)

        with allure.step("Проверить, что пользователи удалены"):
            for user_id in user_ids:
                response = super_admin.api.user_api.get_user(user_id)
                assert response.json() == {}


@allure.feature("Pydantic-модели пользователей")
class TestUserModels:

    @allure.title("Проверка валидации некорректного email")
    @allure.description("Проверка, что модель TestUser отклоняет email неправильного формата.")
    def test_create_user_with_invalid_email(self):
        with allure.step("Создать пользователя с некорректным email"):
            with pytest.raises(ValidationError):
                TestUser(
                    email="invalid_email",
                    fullName="Test User",
                    password="password123",
                    passwordRepeat="password123",
                    roles=[Roles.USER]
                )

    @allure.title("Проверка совпадения паролей")
    @allure.description("Проверка, что модель отклоняет несовпадающие пароли.")
    def test_password_repeat_validation(self):
        with allure.step("Создать пользователя с разными паролями"):
            with pytest.raises(ValidationError):
                TestUser(
                    email="test@example.com",
                    fullName="Test",
                    password="password123",
                    passwordRepeat="different123",
                    roles=[Roles.USER]
                )

    @allure.title("Проверка валидации email")
    @allure.description("Проверка, что модель отклоняет email на русском языке.")
    def test_user_model_rejects_invalid_email(self):
        with allure.step("Создать пользователя с некорректным email"):
            with pytest.raises(ValidationError):
                TestUser(
                    email="не-почта",
                    fullName="Иван",
                    password="12345678",
                    passwordRepeat="12345678"
                )

    @allure.title("Проверка обязательности поля banned")
    @allure.description("Проверка, что модель RegisterUserResponse требует поле banned.")
    def test_response_model_requires_banned(self):
        with allure.step("Создать модель без обязательного поля banned"):
            with pytest.raises(ValidationError):
                RegisterUserResponse(
                    id="123",
                    email="test@example.com",
                    fullName="Test User",
                    verified=True,
                    roles=[Roles.USER],
                    createdAt="2026-12-07T10:00:00Z"
                )
