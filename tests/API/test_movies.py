import pytest
import allure
from utils.data_generator import DataGenerator
from models.base_models import MoviesPage, UpdateMovie, CreateMovieWithoutName


@pytest.mark.smoke
@allure.feature("Тестирование фильмов")
@allure.description("Проверка получения списка фильмов и соответствия ответа модели MoviesPage")
@allure.title("Получение списка фильмов")
def test_get_movies(api_manager):
    with allure.step("Отправляем запрос на получение списка фильмов"):
        response = api_manager.movies_api.get_movies()

    with allure.step("Проверяем соответствие ответа модели MoviesPage"):
        MoviesPage.model_validate(response.json())


@pytest.mark.slow
@allure.feature("Тестирование фильмов")
@allure.description("Проверка получения конкретного фильма по его ID")
@allure.title("Получение фильма по ID")
def test_get_movie(api_manager, created_movie):

    with allure.step("Получаем ID созданного фильма"):
        movie_id = created_movie["id"]

    with allure.step("Отправляем запрос на получение фильма"):
        response = api_manager.movies_api.get_movie(movie_id)

    with allure.step("Проверяем ID и название полученного фильма"):
        assert response.json()["id"] == movie_id
        assert response.json()["name"] == created_movie["name"]

@pytest.mark.regression
@allure.feature("Тестирование фильмов")
@allure.description("Проверка получения списка фильмов с заданными параметрами фильтрации")
@allure.title("Получение списка фильмов с фильтрами")
def test_get_movies_with_filters(super_admin):

    with allure.step("Отправляем запрос на получение фильмов с параметрами"):
        response = super_admin.api.movies_api.get_movies(
            params={
                "pageSize": 10,
                "page": 1,
                "minPrice": 1,
                "maxPrice": 1000,
                "locations": "MSK,SPB",
                "published": True,
                "createdAt": "asc"
            }
        )

    with allure.step("Проверяем успешный статус ответа"):
        assert response.status_code == 200

    with allure.step("Проверяем применение фильтров"):
        movies = response.json()["movies"]

        assert len(movies) > 0

        for movie in movies:
            assert 1 <= movie["price"] <= 1000
            assert movie["location"] in ["MSK", "SPB"]
            assert movie["published"] is True

@pytest.mark.smoke
@pytest.mark.db
@allure.feature("Тестирование фильмов")
@allure.description("Проверка корректности данных фильма и его сохранения в БД")
@allure.title("Создание фильма с корректными данными")
def test_create_movie(api_manager, created_movie, test_movie, db_helper):

    with allure.step("Проверяем данные созданного фильма"):
        assert created_movie["name"] == test_movie.name
        assert created_movie["price"] == test_movie.price
        assert created_movie["location"] == test_movie.location
        assert created_movie["imageUrl"] == test_movie.imageUrl
        assert created_movie["description"] == test_movie.description
        assert created_movie["published"] == test_movie.published
        assert created_movie["genreId"] == test_movie.genreId

    with allure.step("Проверяем сохранение фильма в БД"):
        movie_from_db = db_helper.get_movie_by_name(test_movie.name)
        assert movie_from_db is not None
        assert movie_from_db.name == test_movie.name



@pytest.mark.db
@allure.feature("Тестирование фильмов")
@allure.description("Проверка обновления данных фильма через API и сохранения изменений в БД")
@allure.title("Обновление фильма с проверкой БД")
def test_update_movie(super_admin, created_movie, db_helper):
    with allure.step("Подготавливаем данные для обновления фильма"):
        movie_id = created_movie["id"]
        update_data = UpdateMovie(
            name=DataGenerator.generate_random_movie_name(),
            description=created_movie["description"],
            price=created_movie["price"],
            location=created_movie["location"],
            imageUrl=created_movie["imageUrl"],
            published=created_movie["published"],
            genreId=created_movie["genreId"]
        )

    with allure.step("Обновляем фильм через API"):
        super_admin.api.movies_api.update_movie(movie_id, update_data.model_dump())

    with allure.step("Проверяем обновление фильма через API"):
        get_response = super_admin.api.movies_api.get_movie(movie_id)
        assert get_response.json()["name"] == update_data.name

    with allure.step("Проверяем обновление фильма в базе данных"):
        movie_from_db = db_helper.get_movie_by_name(update_data.name)
        assert movie_from_db is not None
        assert movie_from_db.name == update_data.name



@allure.feature("Тестирование фильмов")
@allure.description("Проверка успешного удаления фильма")
@allure.title("Удаление фильма")
def test_delete_movie(super_admin, test_movie):

    with allure.step("Создаём фильм для удаления"):
        created_movie = super_admin.api.movies_api.create_movie(test_movie)
        movie_id = created_movie.json()["id"]

    with allure.step("Удаляем фильм и проверяем ответ сервера"):
        super_admin.api.movies_api.delete_movie(movie_id)
        super_admin.api.movies_api.get_movie(movie_id, expected_status=404)



@pytest.mark.regression
@pytest.mark.parametrize(
    "min_price, max_price",
    [
        (100, 500),
        (500, 1000),
        (1000, 2000)
    ]
)
@allure.feature("Тестирование фильмов")
@allure.description("Проверка фильтрации фильмов по мин/макс цене")
@allure.title("Фильтрация фильмов по цене от {min_price} до {max_price}")
def test_get_movies_by_price(api_manager, min_price, max_price):

    with allure.step("Отправляем запрос на получение фильмов с фильтром по цене"):
        response = api_manager.movies_api.get_movies(
            params={
                "minPrice": min_price,
                "maxPrice": max_price
            }
        )
    assert response.status_code == 200
    with allure.step("Проверяем, что цены фильмов соответствуют диапазону"):
        for movie in response.json()["movies"]:
            assert movie["price"] >= min_price
            assert movie["price"] <= max_price



@pytest.mark.regression
@allure.feature("Тестирование фильмов")
@allure.description("Проверка, что сервер не позволяет создать фильм без обязательного поля name")
@allure.title("Создание фильма без названия")
def test_create_movie_negative(super_admin, test_movie):

    with allure.step("Подготавливаем данные фильма без обязательного поля name"):
        invalid_movie = CreateMovieWithoutName(
            imageUrl=test_movie.imageUrl,
            price=test_movie.price,
            description=test_movie.description,
            location=test_movie.location,
            published=test_movie.published,
            genreId=test_movie.genreId
        )

    with allure.step("Отправляем запрос на создание фильма и проверяем ошибку 400"):
        super_admin.api.movies_api.create_movie(invalid_movie, expected_status=400)



@pytest.mark.regression
@allure.feature("Тестирование фильмов")
@allure.description("Проверка, что сервер не позволяет создать фильм с уже сущ. данными")
@allure.title("Создание дубликата фильма")
def test_create_movie_duplicate(super_admin, created_movie, test_movie):

    with allure.step("Отправляем запрос на создание дубликата фильма"):
        super_admin.api.movies_api.create_movie(test_movie, expected_status=409)


@pytest.mark.regression
@allure.feature("Тестирование фильмов")
@allure.description("Проверка получения ошибки 404 при запросе несущ. фильма")
@allure.title("Получение несуществующего фильма")
def test_get_movies_id_negative(api_manager):

    with allure.step("Отправляем запрос на получение несущ. фильма"):
        api_manager.movies_api.get_movie(999999999, expected_status=404)


@pytest.mark.regression
@allure.feature("Тестирование фильмов")
@allure.description("Проверка, что сервер не позволяет обновить фильм с несущ. ID")
@allure.title("Обновление несуществующего фильма")
def test_update_negative(super_admin, test_movie):

    with allure.step("Отправляем запрос на обновление несуществующего фильма"):
        super_admin.api.movies_api.update_movie(
            movie_id=999999999,
            data=test_movie,
            expected_status=404
        )


@pytest.mark.regression
@allure.feature("Тестирование фильмов")
@allure.description("Проверка, что сервер возвращает ошибку 404 при удалении фильма с несущ. ID")
@allure.title("Удаление несуществующего фильма")
def test_delete_movie_negative(super_admin):
        super_admin.api.movies_api.delete_movie(
            movie_id=999999999,
            expected_status=404
        )


@pytest.mark.slow
@allure.feature("Тестирование фильмов")
@allure.description("Проверка, что пользователь с ролью USER не может создать фильм")
@allure.title("Запрет создания фильма для пользователя USER")
def test_user_cannot_create_movie(common_user, test_movie):
        common_user.api.movies_api.create_movie(
            test_movie,
            expected_status=403
        )


@pytest.mark.skip(reason='Откл')
@allure.feature("Тестирование фильмов")
@allure.description("Проверка, что пользователь с ролью USER не может удалить фильм")
@allure.title("Запрет удаления фильма для пользователя USER")
def test_common_user_cannot_delete_movie(common_user, created_movie):
        movie_id = created_movie["id"]
        common_user.api.movies_api.delete_movie(
            movie_id,
            expected_status=403
        )
