# Chatroom

A terminal chatroom. Users create an account, log in, and chat with everyone else who is online.

- **Server:** Flask, runs in Docker (`server/`)
- **Database:** MySQL 8.4, runs in its own Docker container (`database/`)
- **Client:** a Python script you run in your terminal (`client/`)

```
chatroom/
├── docker-compose.yml   starts the server and database containers together
├── .env.example         template for the passwords and secret key
├── .env                 your real values (never committed)
├── server/              Flask app: app.py (routes), db.py (SQL), config.py (settings), Dockerfile
├── database/            schema.sql (tables) and Dockerfile
└── client/              client.py
```

## Run it

You need Docker Desktop running and Python 3 with a virtual environment.

1. **Settings:** `.env` must exist next to `docker-compose.yml`. If it doesn't, copy `.env.example` to `.env` and replace the three values with your own random strings.

2. **Start the server and database** from the `chatroom` folder:

   ```
   docker compose up --build
   ```

   The first start takes a minute: MySQL creates the tables from `schema.sql`, and the server waits until MySQL is ready. It's ready when the log shows `Running on http://127.0.0.1:5000`.

3. **Start a client** in a second terminal, from the `chatroom` folder:

   ```
   pip install -r client/requirements.txt
   python client/client.py
   ```

   Start more clients in more terminals to chat between users.

4. **Stop:** press Ctrl+C in the Docker terminal, or run `docker compose down`. Accounts and messages are kept in the `db-data` volume. `docker compose down -v` deletes them, and the next start creates empty tables again.

## How the parts connect

- The client talks only to the server, over HTTP on port 5000. It never connects to MySQL.
- **Login:** the server keeps the logged-in username in a signed session cookie. The client sends that cookie with every request through one `requests.Session()`.
- **Receiving messages:** about once a second, the client asks `GET /messages?after=<last id>` for messages newer than the last one it showed.
- **Storing data:** the server calls the functions in `db.py`, which run parameterized SQL (`%s` placeholders) against MySQL. Passwords are stored only as Werkzeug scrypt hashes.
- **Inside Docker:** the server reaches MySQL at the host name `db`, the service name in `docker-compose.yml`.

## API

| Request | Body | Success | Errors |
|---|---|---|---|
| `POST /register` | `{"username", "password"}` | 201 | 400 missing field, 409 username taken |
| `POST /login` | `{"username", "password"}` | 200 + session cookie | 400 missing field, 401 wrong login |
| `POST /logout` | none | 200 | none |
| `POST /messages` | `{"content"}` | 201 | 400 empty, 401 not logged in |
| `GET /messages?after=<id>` | none | 200 list of `{"id", "username", "content", "sent_at"}` | 401 not logged in |

Every error is JSON: `{"error": "message"}`. If MySQL can't be reached, any route returns 500.

## Running the server without Docker

With MySQL installed locally and `database/schema.sql` loaded, set the database password, then start the server from `server/`:

```
$env:DB_PASSWORD="your-mysql-password"     (PowerShell)
export DB_PASSWORD="your-mysql-password"   (macOS / Linux)
python app.py
```

The other settings default to `127.0.0.1`, port `3306`, database `chatroom` and user `chatroom_app` (see `config.py`).
