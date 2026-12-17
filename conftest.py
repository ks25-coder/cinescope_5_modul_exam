import pytest
import requests
from entities.user import User
from clients.api_manager import ApiManager
from resources.user_creds import SuperAdminCreds
from constants.roles import Roles
from sqlalchemy.orm import Session
from db_requester.db_client import get_db_session
from db_requester.db_helpers import DBHelper
from utils.data_generator import DataGenerator
from models.base_models import RegisterUserResponse, UserResponse, TestUser, CreateMovie
import time



@pytest.fixture(scope="function")
def created_test_user(db_helper):
    """
    Фикстура, которая создает тестового пользователя в БД
    и удаляет его после завершения теста.
    """
    user = db_helper.create_test_user(DataGenerator.generate_user_data())
    yield user

    # Очистка после теста
    if db_helper.get_user_by_id(user.id):
        db_helper.delete_user(user)

@pytest.fixture(scope="session")
def session():
    http_session = requests.Session()
    yield http_session
    http_session.close()

@pytest.fixture(scope="session")
def api_manager(session):
    return ApiManager(session)

@pytest.fixture
def test_user() -> TestUser:
    random_password = DataGenerator.generate_random_password()

    return TestUser(
        email=DataGenerator.generate_random_email(),
        fullName=DataGenerator.generate_random_name(),
        password=random_password,
        passwordRepeat=random_password,
        roles=[Roles.USER]
    )

@pytest.fixture(scope="function")
def registered_user(api_manager, test_user, super_admin):
    response = api_manager.auth_api.register_user(test_user).json()

    registered_user_data = test_user.model_dump()
    registered_user_data["id"] = response["id"]

    yield registered_user_data
    super_admin.api.user_api.delete_user(response["id"])


@pytest.fixture(scope="function")
def unauthenticated_api_manager(registered_user):
    http_session = requests.Session()
    yield ApiManager(http_session)
    http_session.close()

@pytest.fixture(scope="function")
def authenticated_user(api_manager, test_user):
    response = api_manager.auth_api.register_user(test_user)
    user_id = response.json()["id"]

    api_manager.auth_api.authenticate(
        (test_user.email, test_user.password)
    )

    authenticated_user_data = test_user.model_dump()
    authenticated_user_data["id"] = user_id

    return authenticated_user_data

@pytest.fixture
def user_session():
    user_pool = []

    def _create_user_session():
        session = requests.Session()
        user_session = ApiManager(session)
        user_pool.append(user_session)
        return user_session

    yield _create_user_session

    for user in user_pool:
        user.close_session()

@pytest.fixture
def super_admin(user_session):
    new_session = user_session()

    super_admin = User(
        SuperAdminCreds.USERNAME,
        SuperAdminCreds.PASSWORD,
        [Roles.SUPER_ADMIN.value],
        new_session)

    super_admin.api.auth_api.authenticate(super_admin.creds)
    return super_admin

@pytest.fixture(scope="function")
def creation_user_data(test_user: TestUser) -> TestUser:
    return test_user.model_copy(update={
        "verified": True,
        "banned": False
    })


@pytest.fixture
def common_user(user_session, super_admin, creation_user_data):
    new_session = user_session()
    response = super_admin.api.user_api.create_user(creation_user_data)
    user_id = response.json()["id"]
    common_user = User(
        creation_user_data.email,
        creation_user_data.password,
        [Roles.USER.value],
        new_session
    )
    common_user.api.auth_api.authenticate(common_user.creds)
    yield common_user
    super_admin.api.user_api.delete_user(user_id)


@pytest.fixture(scope="function")
def test_movie():
    return CreateMovie(
        name=DataGenerator.generate_random_movie_name(),
        imageUrl="https://example.com/image.png",
        price=DataGenerator.generate_random_price(),
        description=DataGenerator.generate_random_description(),
        location=DataGenerator.generate_random_location(),
        published=DataGenerator.generate_random_published(),
        genreId=DataGenerator.generate_random_genre_id()
    )


@pytest.fixture(scope="function")
def created_movie(super_admin, test_movie):
    response = super_admin.api.movies_api.create_movie(test_movie)
    movie = response.json()

    yield movie

    super_admin.api.movies_api.delete_movie(movie["id"])

@pytest.fixture
def admin(user_session, super_admin, creation_user_data):
    new_session = user_session()

    admin_data = creation_user_data.model_copy(
        update={"roles": [Roles.USER]}
    )
    response = super_admin.api.user_api.create_user(admin_data)
    user_id = response.json()["id"]
    super_admin.api.user_api.edit_user(
        user_id,
        {
            "roles": [Roles.ADMIN.value],
            "verified": True,
            "banned": False
        }
    )

    admin = User(
        admin_data.email,
        admin_data.password,
        [Roles.ADMIN.value],
        new_session
    )

    admin.api.auth_api.authenticate(admin.creds)
    yield admin
    super_admin.api.user_api.delete_user(user_id)

@pytest.fixture(scope="module")
def db_session() -> Session:
    db_session = get_db_session()
    yield db_session
    db_session.close()

@pytest.fixture
def delay_between_retries():
    time.sleep(2)  # Задержка в 2 секунды
    yield

@pytest.fixture
def db_helper(db_session):
    """Создаёт помощника для выполнения запросов к БД."""
    return DBHelper(db_session)

