import sqlite3
import hashlib
import os
import secrets
from datetime import datetime, timedelta, timezone

db_name = "customers.db"

def get_connection():
    return sqlite3.connect(db_name)

# ახალი ბაზის შექმნა, თუ ის არ არსებობს
def init_db():
    with get_connection() as conn:
        conn.execute(""" 
            create table if not exists customers (
            id integer primary key autoincrement,
            name TEXT not null,
            email TEXT unique not null,
            password TEXT not null,
            salt TEXT not null,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.execute("""
            create table if not exists sessions (
            token_hash TEXT primary key,
            user_id integer not null,
            expires_at TEXT not null,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            foreign key (user_id) references customers(id) on delete cascade
            )
        """)

# პაროლის შენახვა hash-ს გამოყენებით
def hash_password(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 100_000).hex()

# მომხმარებლის რეგისტრაცია ბაზაში
def register_user(name, email, password):
    salt = os.urandom(16).hex()
    password_hash = hash_password(password, salt)
    try:
        with get_connection() as conn:
            conn.execute(
                "insert into customers(name, email, password, salt) values (?, ?, ?, ?)",
                (name, email.strip().lower(), password_hash, salt),
            )
        return True
    except sqlite3.IntegrityError:
        return False

# ლოგინის შემოწმება
# ლოგინის შემოწმება
def check_login(email, password):
    with get_connection() as conn:
        row = conn.execute(
            "select password, salt from customers where email = ?",  # <-- password_hash-ის ნაცვლად password
            (email.strip().lower(),),
        ).fetchone()
    if row is None:
        return False  # მომხმარებელი არ არსებობს
    stored_hash, salt = row
    return hash_password(password, salt) == stored_hash


# ამოწმებს, არსებობს თუ არა მომხმარებელი ამ მეილით
def email_exists(email):
    with get_connection() as conn:
        row = conn.execute(
            "select 1 from customers where email = ?",
            (email.strip().lower(),),
        ).fetchone()
    return row is not None

# Return basic public profile info without password or salt
def get_user(email):
    with get_connection() as conn:
        row = conn.execute(
            "select id, name, email, created_at from customers where email = ?",
            (email.strip().lower(),),
        ).fetchone()
    if row is None:
        return None
    return {
        "id": row[0],
        "name": row[1],
        "email": row[2],
        "created_at": row[3],
    }

# Hash session token before storing it in the database
def _hash_token(token):
    return hashlib.sha256(token.encode()).hexdigest()

# Create a persistent session token valid for the given number of days
def create_session(user_id, days=30):
    token = secrets.token_urlsafe(32)
    token_hash = _hash_token(token)
    now = datetime.now(timezone.utc)
    expires_at = (now + timedelta(days=days)).isoformat()
    with get_connection() as conn:
        conn.execute("delete from sessions where expires_at <= ?", (now.isoformat(),))
        conn.execute(
            "insert into sessions(token_hash, user_id, expires_at) values (?, ?, ?)",
            (token_hash, user_id, expires_at),
        )
    return token

# Return public user info for a valid, non-expired session token
def get_user_by_session(token):
    if not token:
        return None
    token_hash = _hash_token(token)
    with get_connection() as conn:
        row = conn.execute(
            """
            select s.expires_at, c.id, c.name, c.email, c.created_at
            from sessions s
            join customers c on c.id = s.user_id
            where s.token_hash = ?
            """,
            (token_hash,),
        ).fetchone()
    if row is None:
        return None
    expires_at = datetime.fromisoformat(row[0])
    if expires_at <= datetime.now(timezone.utc):
        delete_session(token)
        return None
    return {
        "id": row[1],
        "name": row[2],
        "email": row[3],
        "created_at": row[4],
    }

# Delete a stored session token (used on logout or expiration)
def delete_session(token):
    if not token:
        return
    token_hash = _hash_token(token)
    with get_connection() as conn:
        conn.execute("delete from sessions where token_hash = ?", (token_hash,))

# მომხმარებლის პაროლის განახლება ახალი salt-ითა და ჰეშით.
# პაროლის შეცვლის შემდეგ შლის ამ მომხმარებლის ყველა ძველ სესიას (Remember Me ტოკენებს).
def update_password(email, new_password):
    normalized_email = email.strip().lower()
    salt = os.urandom(16).hex()
    password_hash = hash_password(new_password, salt)
    with get_connection() as conn:
        cursor = conn.execute(
            "update customers set password = ?, salt = ? where email = ?",
            (password_hash, salt, normalized_email),
        )
        if cursor.rowcount > 0:
            conn.execute(
                """
                delete from sessions
                where user_id = (select id from customers where email = ?)
                """,
                (normalized_email,),
            )
            return True
    return False

def reset_database():
    """წაშლის ბაზას და შექმნის ახალს"""
    if os.path.exists(db_name):
        os.remove(db_name)
    init_db()

# reset_database()
init_db()  # ბაზის ინიციალიზაცია, თუ ის არ არსებობს