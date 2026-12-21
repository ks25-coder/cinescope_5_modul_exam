
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator

from constants.roles import Roles


EMAIL_PATTERN = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"


class TestUser(BaseModel):
    """Тело запроса на создание пользователя (POST /register и POST /user)"""

    email: str = Field(..., pattern=EMAIL_PATTERN, description="Email пользователя")
    fullName: str = Field(..., min_length=1, max_length=100)
    password: str = Field(..., min_length=8, max_length=20)
    passwordRepeat: str = Field(..., min_length=8, max_length=20)
    roles: list[Roles] = [Roles.USER]
    verified: Optional[bool] = None
    banned: Optional[bool] = None

    __test__ = False

    @field_validator("passwordRepeat")
    def check_password_repeat(cls, value: str, info) -> str:
        """passwordRepeat обязан совпадать с password"""
        if "password" in info.data and value != info.data["password"]:
            raise ValueError("passwordRepeat не совпадает с password")
        return value


class RegisterUserResponse(BaseModel):
    """Ответ на POST /register и POST /user"""

    id: str
    email: str = Field(..., pattern=EMAIL_PATTERN)
    fullName: str = Field(..., min_length=1, max_length=100)
    verified: bool
    banned: bool
    roles: list[Roles]
    createdAt: datetime


class UserResponse(BaseModel):
    id: str
    email: str
    fullName: str
    password: str
    createdAt: str
    updatedAt: str
    verified: bool
    banned: bool
    roles: list[Roles]

class GetUserResponse(BaseModel):
    """Модель ответа на GET /user/{locator}"""
    id: str
    email: str
    fullName: str
    createdAt: datetime
    verified: bool
    banned: bool
    roles: list[Roles]



class Genre(BaseModel):
    name: str


class ReviewUser(BaseModel):
    fullName: str


class MovieReviewResponse(BaseModel):
    userId: str
    rating: float
    text: str
    createdAt: datetime
    user: ReviewUser

class Movie(BaseModel):
    """Модель фильма в ответе GET /movies"""

    id: int
    name: str
    description: str
    genreId: int
    imageUrl: str
    price: float
    rating: float
    location: str
    published: bool
    createdAt: datetime
    genre: Genre


class MovieDetails(BaseModel):
    """Модель ответа GET /movies/{id}"""

    id: int
    name: str
    description: str
    genreId: int
    imageUrl: str
    price: float
    rating: float
    location: str
    published: bool
    createdAt: datetime
    genre: Genre
    reviews: list[MovieReviewResponse]


class CreateMovie(BaseModel):
    """Модель данных для создания фильма"""
    name: str
    imageUrl: Optional[str] = None
    price: float
    description: str
    location: str
    published: bool
    genreId: int

class UpdateMovie(BaseModel):
    """Модель данных для обновления фильма"""
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    location: Optional[str] = None
    imageUrl: Optional[str] = None
    published: Optional[bool] = None
    genreId: Optional[int] = None

class MoviesPage(BaseModel):
    """Модель ответа GET /movies"""

    movies: list[Movie]
    count: int
    page: int
    pageSize: int
    pageCount: int

class CreateMovieWithoutName(BaseModel):
    """Модель данных фильма без обязательного поля name"""
    imageUrl: str
    price: float
    description: str
    location: str
    published: bool
    genreId: int

class LoginUser(BaseModel):
    """Модель данных для авторизации пользователя"""

    email: str
    password: str