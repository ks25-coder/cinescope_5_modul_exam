import pytest
import random
import allure

from db_requester.db_models import AccountTransactionTemplate
from sqlalchemy.orm import Session
from db_models.movies import MovieDBModel
from datetime import datetime


@pytest.mark.db
@allure.feature("База данных")
@allure.title("Проверка доступности DB сессии")
@allure.description("Проверка, что фикстура db_session возвращает объект сессии")
def test_db_session_is_available(db_session):
    with allure.step("Проверить наличие DB-сессии"):
        assert db_session is not None


@pytest.mark.db
@allure.feature("База данных")
@allure.title("Проверка доступности DBHelper")
@allure.description("Проверка, что фикстура db_helper возвращает объект для работы с БД")
def test_db_helper_is_available(db_helper):
    with allure.step("Проверить наличие DBHelper"):
        assert db_helper is not None


@pytest.mark.db
@allure.feature("База данных")
@allure.title("Поиск пользователя по email")
@allure.description("Проверка получения созданного пользователя из БД по email.")
def test_get_user_by_email(db_helper, created_test_user):
    with allure.step("Найти пользователя по email"):
        user = db_helper.get_user_by_email(created_test_user.email)

    with allure.step("Проверить найденного пользователя"):
        assert user is not None
        assert user.email == created_test_user.email


@pytest.mark.db
@allure.feature("База данных")
@allure.title("Поиск несуществующего пользователя")
@allure.description("Проверка, что при поиске отсутствующего пользователя возвращается None")
def test_get_user_by_email_not_found(db_helper):
    with allure.step("Найти пользователя по несуществующему email"):
        user = db_helper.get_user_by_email("not_existing_user_123@example.com")

    with allure.step("Проверить результат поиска"):
        assert user is None


@pytest.mark.db
@allure.feature("База данных")
@allure.title("Поиск несуществующего фильма")
@allure.description("Проверка, что при поиске отсутствующего фильма возвращается None")
def test_get_movie_by_name_not_found(db_helper):
    with allure.step("Найти фильм по несуществующему названию"):
        movie = db_helper.get_movie_by_name("Несуществующий фильм 12345")

    with allure.step("Проверить результат поиска"):
        assert movie is None


@pytest.mark.db
@allure.feature("База данных")
@allure.title("Проверка запросов к БД")
@allure.description("Проверка поиска пользователя по ID и email")
def test_db_requests(db_helper, created_test_user):
    with allure.step("Проверить поиск пользователя по ID"):
        assert created_test_user == db_helper.get_user_by_id(created_test_user.id)

    with allure.step("Проверить существование пользователя по email"):
        assert db_helper.user_exists_by_email(created_test_user.email)


@pytest.mark.api
@pytest.mark.db
@allure.feature("Работа с фильмами")
@allure.title("Жизненный цикл фильма в БД")
@allure.description("Проверка создания и удаления фильма через API с проверкой изменений в БД")
def test_movie_lifecycle_in_db(super_admin, db_helper, test_movie):
    with allure.step("Проверить отсутствие фильма в БД до создания"):
        assert db_helper.get_movie_by_name(test_movie.name) is None

    with allure.step("Создать фильм через API"):
        response = super_admin.api.movies_api.create_movie(test_movie)
        movie = response.json()
        movie_id = movie["id"]

    try:
        with allure.step("Проверить появление фильма в БД"):
            movie_in_db = db_helper.get_movie_by_id(movie_id)
            assert movie_in_db is not None
            assert movie_in_db.name == test_movie.name
            assert movie_in_db.price == test_movie.price

        with allure.step("Удалить фильм через API"):
            super_admin.api.movies_api.delete_movie(movie_id)

        with allure.step("Проверить удаление фильма из БД"):
            assert db_helper.get_movie_by_id(movie_id) is None

    finally:
        with allure.step("Удалить фильм, если он остался в БД"):
            if db_helper.get_movie_by_id(movie_id):
                super_admin.api.movies_api.delete_movie(movie_id)


def transfer_money(session, from_account, to_account, amount):
    """
    Переводит деньги с одного счета на другой.
    :param session: Сессия SQLAlchemy.
    :param from_account_id: ID счета, с которого списываются деньги.
    :param to_account_id: ID счета, на который зачисляются деньги.
    :param amount: Сумма перевода.
    """

    from_account = session.query(AccountTransactionTemplate).filter_by(user=from_account).one()
    to_account = session.query(AccountTransactionTemplate).filter_by(user=to_account).one()

    if from_account.balance < amount:
        raise ValueError("Недостаточно средств на счете")

    from_account.balance -= amount
    to_account.balance += amount

    session.commit()


@pytest.mark.db
@allure.feature("Транзакции")
@allure.title("Успешный перевод денег между счетами")
@allure.description("Проверка изменения балансов счетов после успешного перевода")
def test_accounts_transaction_template(db_session: Session):
    with allure.step("Создать счета в БД"):
        stan = AccountTransactionTemplate(user=f"Stan_{random.randint(1000, 999999)}", balance=1000)
        bob = AccountTransactionTemplate(user=f"Bob_{random.randint(1000, 999999)}", balance=500)
        db_session.add_all([stan, bob])
        db_session.commit()

    with allure.step("Проверить начальные балансы"):
        assert stan.balance == 1000
        assert bob.balance == 500

    try:
        with allure.step("Выполнить перевод денег"):
            transfer_money(db_session, from_account=stan.user, to_account=bob.user, amount=200)

        with allure.step("Проверить балансы после перевода"):
            assert stan.balance == 800
            assert bob.balance == 700

    except Exception as e:
        db_session.rollback()
        pytest.fail(f"Ошибка при переводе денег: {e}")

    finally:
        with allure.step("Удалить тестовые счета"):
            db_session.delete(stan)
            db_session.delete(bob)
            db_session.commit()


@pytest.mark.db
@allure.feature("Транзакции")
@allure.title("Перевод при недостатке средств")
@allure.description("Проверка, что перевод не выполняется, если на счете недостаточно денег")
def test_accounts_transaction_not_enough_money(db_session: Session):
    with allure.step("Создать счета в БД"):
        stan = AccountTransactionTemplate(user=f"Stan_{random.randint(1000, 999999)}", balance=100)
        bob = AccountTransactionTemplate(user=f"Bob_{random.randint(1000, 999999)}", balance=500)
        db_session.add_all([stan, bob])
        db_session.commit()

    try:
        with allure.step("Проверить начальные балансы"):
            assert stan.balance == 100
            assert bob.balance == 500

        with allure.step("Проверить отказ при переводе большей суммы"):
            with pytest.raises(ValueError):
                transfer_money(db_session, from_account=stan.user, to_account=bob.user, amount=200)

        with allure.step("Проверить, что балансы не изменились"):
            assert stan.balance == 100
            assert bob.balance == 500

    finally:
        with allure.step("Удалить тестовые счета"):
            db_session.delete(stan)
            db_session.delete(bob)
            db_session.commit()


@pytest.mark.api
@pytest.mark.db
@allure.feature("Работа с фильмами")
@allure.title("Удаление фильма")
@allure.description("Проверка удаления фильма через API и получения ответа 404 после удаления")
def test_delete_movie(super_admin, db_helper, test_movie):
    with allure.step("Создать тестовый фильм через API"):
        response = super_admin.api.movies_api.create_movie(test_movie)
        movie_id = response.json()["id"]

    try:
        with allure.step("Проверить наличие фильма в БД"):
            movie = db_helper.get_movie_by_id(movie_id)
            assert movie is not None

        with allure.step("Удалить фильм через API"):
            delete_response = super_admin.api.movies_api.delete_movie(movie_id)
            assert delete_response.status_code == 200

        with allure.step("Проверить, что фильм больше не доступен"):
            get_response = super_admin.api.movies_api.get_movie(
                movie_id,
                expected_status=404
            )
            assert get_response.status_code == 404

        with allure.step("Проверить удаление фильма из БД"):
            assert db_helper.get_movie_by_id(movie_id) is None

    finally:
        with allure.step("Удалить фильм, если он остался в БД"):
            if db_helper.get_movie_by_id(movie_id):
                super_admin.api.movies_api.delete_movie(movie_id)