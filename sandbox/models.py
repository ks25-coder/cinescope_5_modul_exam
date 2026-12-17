"""Модели песочницы. Повторяют реальную структуру ответов Cinescope /movies."""
from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict, model_validator, field_validator, ValidationInfo

class StrictBase(BaseModel):
    model_config = ConfigDict(extra="forbid")

class Location(str, Enum):
    MSK = "MSK"
    SPB = "SPB"

# --- самые внутренние модели ---

class Genre(StrictBase):
    id: Optional[int] = None
    name: str

class ReviewUser(StrictBase):
    """Автор отзыва. Приходит как {"fullName": "Melissa Ellis"}."""
    fullName: str

# --- средний уровень ---

class Review(StrictBase):
    userId: str
    text: str
    rating: int = Field(..., ge=0, le=5)
    createdAt: datetime
    user: ReviewUser            # вложенная модель

class Movie(StrictBase):
    id: int = Field(strict=True)
    name: str
    description: str
    genreId: int
    imageUrl: str
    price: int
    rating: float = Field(..., ge=0, le=5)
    location: Location
    published: bool
    createdAt: datetime
    genre: Genre                # вложенная модель

# --- то, что реально возвращают эндпоинты ---

class MoviesPage(StrictBase):
    """Ответ GET /movies - страница со списком фильмов."""
    movies: list[Movie]         # список вложенных моделей
    count: int
    page: int
    pageSize: int
    pageCount: int

class MovieDetails(Movie):
    """Ответ GET /movies/{id} - тот же фильм, но ещё и с отзывами.

    Наследуемся от Movie, чтобы не переписывать 11 полей заново.
    """
    reviews: list[Review]

class CardType(str, Enum):
    VISA = "Visa"
    AMEX = "American Express"

class TypedCard(BaseModel):
    pan: str = Field(..., min_length=16, max_length=16)
    cvc: str = Field(..., min_length=3, max_length=4)
    card_type: CardType

    @model_validator(mode="after")
    def check_cvc_length(self):
        expected = 3 if self.card_type == CardType.VISA else 4
        if len(self.cvc) != expected:
            raise ValueError(f"CVC для {self.card_type.value} должен быть {expected} цифры")
        return self        # возвращаем саму модель


class CardBefore(BaseModel):
    card_type: CardType

    @model_validator(mode="before")
    @classmethod
    def normalize_card_type(cls, data):
        if isinstance(data, dict):
            if data.get("card_type") == "visa":
                data["card_type"] = "Visa"

        return data

class RegistrationUser(BaseModel):
    email: str = Field(..., pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    password: str = Field(..., min_length=8)
    passwordRepeat: str
    fullName: str

    @field_validator("passwordRepeat")
    @classmethod
    def check_password_repeat(cls, value: str, info: ValidationInfo) -> str:
        if value != info.data["password"]:
            raise ValueError("Пароли не совпадают")

        return value

    @model_validator(mode="before")
    @classmethod
    def strip_full_name(cls, data):
        if isinstance(data, dict):
            data = data.copy()

            if isinstance(data.get("fullName"), str):
                data["fullName"] = data["fullName"].strip()

        return data