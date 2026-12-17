from sqlalchemy import Column, String, Integer
from db_models.base import Base

# Модель для таблицы accounts_transaction_template
class AccountTransactionTemplate(Base):  # Создаём ORM-модель, наследуемся от общего Base
    __tablename__ = 'accounts_transaction_template'  # Указываем название таблицы в PostgreSQL

    user = Column(String, primary_key=True)  # Поле user: строка, первичный ключ (уникальный идентификатор счёта)
    balance = Column(Integer, nullable=False)  # Поле balance: целое число, не может быть пустым (NULL)