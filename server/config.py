import os

SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-me")
SERVER_PORT = int(os.environ.get("SERVER_PORT", "5000"))
DB_HOST = os.environ.get("DB_HOST", "127.0.0.1")
DB_PORT = int(os.environ.get("DB_PORT", "3306"))
DB_NAME = os.environ.get("DB_NAME", "chatroom")
DB_USER = os.environ.get("DB_USER", "chatroom_app")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "chat")
