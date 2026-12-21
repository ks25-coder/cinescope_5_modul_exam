import random
import string
import uuid
import datetime

class DataGenerator:

    @staticmethod
    def generate_random_password():
        letters = random.choices(string.ascii_letters, k=6)
        digits = random.choices(string.digits, k=2)

        password = letters + digits
        password.append(random.choice(string.ascii_lowercase))
        password.append(random.choice(string.ascii_uppercase))

        random.shuffle(password)

        return ''.join(password)

    @staticmethod
    def generate_random_email():
        return f'user{random.randint(1000, 999999)}@example.com'

    @staticmethod
    def generate_random_name():
        names = ['Maria', 'Daniel', 'Alexander', 'Sophie', 'Robert']
        return random.choice(names)

    @staticmethod
    def generate_random_movie_name():
        return "Test Movie " + str(uuid.uuid4())

    @staticmethod
    def generate_random_price():
        return random.randint(100, 1000)

    @staticmethod
    def generate_random_description():
        descriptions = ['An exciting adventure', 'A story about friendship', 'A mysterious journey']
        return random.choice(descriptions)

    @staticmethod
    def generate_random_location():
        locations = ['MSK', 'SPB']
        return random.choice(locations)

    @staticmethod
    def generate_random_published():
        published = [True, False]
        return random.choice(published)

    @staticmethod
    def generate_random_genre_id():
        genre_ids = [7, 8, 9, 10]
        return random.choice(genre_ids)

    @staticmethod
    def generate_user_data() -> dict:
        """Генерирует данные для тестового пользователя."""
        return {
            'id': str(uuid.uuid4()),
            'email': DataGenerator.generate_random_email(),
            'full_name': DataGenerator.generate_random_name(),
            'password': DataGenerator.generate_random_password(),
            'created_at': datetime.datetime.now(),
            'updated_at': datetime.datetime.now(),
            'verified': False,
            'banned': False,
            'roles': '{USER}'
        }

    @staticmethod
    def generate_random_int(max_value: int) -> int:
        return random.randint(0, max_value)