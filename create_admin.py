from pymongo import MongoClient
from werkzeug.security import generate_password_hash

client = MongoClient("mongodb://localhost:27017/")
db = client["skin_ritual_db"]

users_collection = db["users"]

admin_email = "admin@skinritual.com"
admin_password = "admin123"

existing_admin = users_collection.find_one({"email": admin_email})

if existing_admin:
    print("Адміністратор вже існує.")
else:
    admin = {
        "name": "Адмін",
        "email": admin_email,
        "password": generate_password_hash(admin_password),
        "role": "admin"
    }

    users_collection.insert_one(admin)

    print("Адміністратора успішно створено!")
    print("Email:", admin_email)
    print("Password:", admin_password)