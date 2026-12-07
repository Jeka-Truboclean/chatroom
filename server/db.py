import mysql.connector
from mysql.connector import errorcode

import config


class DatabaseError(Exception):
    pass


def get_db():
    return mysql.connector.connect(
        host=config.DB_HOST,
        port=config.DB_PORT,
        user=config.DB_USER,
        password=config.DB_PASSWORD,
        database=config.DB_NAME,
    )


def create_user(username, password_hash):
    try:
        with get_db() as db:
            with db.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO users (username, password_hash) "
                    "VALUES (%s, %s)",
                    (username, password_hash),
                )
            db.commit()
    except mysql.connector.IntegrityError as exc:
        if exc.errno == errorcode.ER_DUP_ENTRY:
            return False
        raise DatabaseError("Could not create user.") from exc
    except mysql.connector.Error as exc:
        raise DatabaseError("Could not create user.") from exc

    return True


def find_user(username):
    try:
        with get_db() as db:
            with db.cursor(dictionary=True) as cursor:
                cursor.execute(
                    "SELECT username, password_hash FROM users "
                    "WHERE username = %s",
                    (username,),
                )
                return cursor.fetchone()
    except mysql.connector.Error as exc:
        raise DatabaseError("Could not find user.") from exc


def add_message(username, content):
    try:
        with get_db() as db:
            with db.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO messages (username, content) VALUES (%s, %s)",
                    (username, content),
                )
            db.commit()
    except mysql.connector.Error as exc:
        raise DatabaseError("Could not save message.") from exc


def messages_after(message_id):
    try:
        with get_db() as db:
            with db.cursor(dictionary=True) as cursor:
                cursor.execute(
                    """
                    SELECT message_id AS id, username, content, sent_at
                    FROM messages
                    WHERE message_id > %s
                    ORDER BY message_id
                    """,
                    (message_id,),
                )
                return cursor.fetchall()
    except mysql.connector.Error as exc:
        raise DatabaseError("Could not load messages.") from exc
