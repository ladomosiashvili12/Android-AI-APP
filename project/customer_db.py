import sqlite3
import hashlib
import os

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

def reset_database():
    """წაშლის ბაზას და შექმნის ახალს"""
    if os.path.exists(db_name):
        os.remove(db_name)
    init_db()

# reset_database()
init_db()  # ბაზის ინიციალიზაცია, თუ ის არ არსებობს