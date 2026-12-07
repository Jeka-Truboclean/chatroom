import os
from time import sleep
from getpass import getpass
from threading import Thread

import requests

SERVER = os.environ.get("CHATROOM_SERVER", "http://127.0.0.1:5000")


def receive_messages(cookies, username):
    last_id = 0

    try:
        with requests.Session() as session:
            session.cookies.update(cookies)

            while True:
                response = session.get(
                    f"{SERVER}/messages",
                    params={"after": last_id},
                    timeout=5,
                )
                response.raise_for_status()

                for message in response.json():
                    last_id = message["id"]
                    if message["username"] != username:
                        print(
                            f"\n{message['username']}: {message['content']}",
                            flush=True,
                        )

                sleep(1)

    except requests.RequestException:
        print("\nLost the connection for incoming messages.", flush=True)


def log_in_or_register(session):
    while True:
        print("\n1. Log in")
        print("2. Create an account")
        choice = input("Choose 1 or 2: ").strip()

        if choice == "1":
            route = "/login"
        elif choice == "2":
            route = "/register"
        else:
            print("Please enter 1 or 2.")
            continue

        username = input("Username: ").strip()
        password = getpass("Password: ")

        response = session.post(
            SERVER + route,
            json={"username": username, "password": password},
            timeout=5,
        )
        result = response.json()

        if response.ok and choice == "1":
            return result["username"]

        if response.ok:
            print(result["message"])
        else:
            print(result["error"])


def main():
    with requests.Session() as session:
        username = None

        try:
            username = log_in_or_register(session)
            listener = Thread(
                target=receive_messages,
                args=(session.cookies.copy(), username),
                daemon=True,
            )
            listener.start()

            print("\nYou are in the chatroom. Press Ctrl+C to log out.")

            while True:
                message = input("> ").strip()
                if not message:
                    continue

                response = session.post(
                    f"{SERVER}/messages",
                    json={"content": message},
                    timeout=5,
                )

                if not response.ok:
                    print(response.json()["error"])

        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
        except requests.RequestException:
            print("\nCould not communicate with the Flask server.")
        finally:
            if username is not None:
                try:
                    response = session.post(f"{SERVER}/logout", timeout=3)
                    response.raise_for_status()
                except requests.RequestException:
                    print("The server could not confirm logout.")


if __name__ == "__main__":
    main()
