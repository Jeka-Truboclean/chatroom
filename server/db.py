from datetime import datetime, timezone


class DatabaseError(Exception):
    pass


users = {}
messages = []


def create_user(username, password_hash):
    if username in users:
        return False
    users[username] = {"username": username, "password_hash": password_hash}
    return True


def find_user(username):
    return users.get(username)


def add_message(username, content):
    messages.append({
        "id": len(messages) + 1,
        "username": username,
        "content": content,
        "sent_at": datetime.now(timezone.utc).replace(tzinfo=None),
    })


def messages_after(message_id):
    return [
        dict(message) for message in messages if message["id"] > message_id
    ]