import os
from dotenv import load_dotenv

load_dotenv()

class SuperAdminCreds:
    USERNAME = os.getenv('SUPER_ADMIN_USERNAME')
    PASSWORD = os.getenv('SUPER_ADMIN_PASSWORD')

print("USERNAME загружен:", bool(SuperAdminCreds.USERNAME))
print("PASSWORD загружен:", bool(SuperAdminCreds.PASSWORD))