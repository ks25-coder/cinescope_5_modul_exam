"""Песочница. Запуск: python -m sandbox.playground"""
import sys
from constants.roles import Roles
from pydantic import ConfigDict, ValidationError
from models.base_models import TestUser
from sandbox import payloads
from sandbox.models import MovieDetails, MoviesPage, TypedCard, CardType, CardBefore, RegistrationUser

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

def title(text):
    print(f"\n{'=' * 15} {text} {'=' * 15}")

title("1. Один вызов разбирает всё дерево")
page = MoviesPage(**payloads.MOVIES_PAGE)
print("ID первого жанра:", page.movies[0].genre.id)
print("тип page.movies         :", type(page.movies).__name__)
print("тип page.movies[0]      :", type(page.movies[0]).__name__)
print("тип page.movies[0].genre:", type(page.movies[0].genre).__name__)
print("доступ через точку      :", page.movies[0].genre.name)
print("Жанр второго фильма:", page.movies[1].genre.name)

title("2. Три уровня вложенности")
details = MovieDetails(**payloads.MOVIE_DETAILS)

print("фильм               :", details.name)
print("жанр (уровень 2)    :", details.genre.name)
print("автор отзыва (ур. 3):", details.reviews[0].user.fullName)
print("createdAt стал      :", type(details.createdAt).__name__)
print("location стал       :", repr(details.location))

title("3. Ошибка внутри вложенной модели")
try:
    MoviesPage(**payloads.BROKEN_TYPES)
except ValidationError as e:
    print(e)
    print("\nloc-кортежи:")
    for err in e.errors():
        print("   ", err["loc"], "->", err["type"])

title("4. Поломка на третьем уровне")
try:
    MovieDetails(**payloads.BROKEN_DEEP)
except ValidationError as e:
    for err in e.errors():
        print("   ", ".".join(str(p) for p in err["loc"]), "->", err["msg"])

title("5. Пропала вложенная модель")
try:
    MoviesPage(**payloads.MISSING_NESTED)
except ValidationError as e:
    for err in e.errors():
        print("   ", err["loc"], "->", err["msg"])


user_data = {
    "email": "test@mail.com",
    "fullName": "Иван",
    "password": "12345678",
    "passwordRepeat": "12345678",
    "roles": [Roles.USER.value]
}

user = TestUser(**user_data)

print(user.model_dump_json())
print(user.model_dump_json(exclude_unset=True))
print(user.model_dump_json(exclude_none=True))
print(user.model_dump())
print(user.model_dump_json())

title("6. Запрет лишних полей")

try:
    MoviesPage(**payloads.WITH_EXTRA_FIELDS)
except ValidationError as e:
    for err in e.errors():
        print(err["loc"], "->", err["msg"])

print("\n=============== 7. Проверка совпадения паролей ===============")

user_data = {
    "email": "не-почта",
    "fullName": "Иван",
    "password": "12345678",
    "passwordRepeat": "12345678",
    "roles": [Roles.USER.value]
}

try:
    user = TestUser(**user_data)
    print("Пользователь создан:", user.email)
except ValidationError as e:
    print(e)

print("\n=============== 8. Проверка типа карты ===============")

card = TypedCard(
    pan="1234567890123456",
    cvc="1234",
    card_type=CardType.AMEX
)

print(card)


print("\n=============== 9. Проверка mode before ===============")

card = CardBefore(card_type="visa")
print(card)


print("\n=============== 10. Проверка RegistrationUser пробелы ===============")

user = RegistrationUser(
    email="test@mail.com",
    password="12345678",
    passwordRepeat="12345678",
    fullName="  Иван Петров  "
)

print(user.fullName)