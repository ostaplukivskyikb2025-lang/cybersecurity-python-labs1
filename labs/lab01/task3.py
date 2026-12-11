"""Завдання 3: хешування, CSV-база та JSON-логування."""

import csv
import functools
import hashlib
import hmac
import json
from datetime import datetime
from pathlib import Path

from shared.student import STUDENT_NAME, VARIANT_NUMBER

MIN_PASSWORD_LENGTH = 8
SALT = str(VARIANT_NUMBER).zfill(5)

DATA_DIR = Path(__file__).parent / "data"
USERS_FILE = DATA_DIR / "users.csv"
LOG_FILE = DATA_DIR / "log.json"

users_to_register = (
    ("alice", "Alice#2024"),
    ("bob", "B0b_Secure!"),
    ("charlie", "Ch@rlie2024"),
    ("diana", "D1ana$Pass"),
    ("eve", "Ev3_Hacker!"),
    ("frank", "Fr@nk12345"),
    ("grace", "Gr@ce#2024"),
    ("heidi", "H3idi_Pass!"),
    ("ivan", "Iv@n_Cyber1"),
    ("judy", "Jud7#Secure"),
)


class ValidationError(Exception):
    """Власний виняток: пароль не пройшов перевірку."""


def generate_hash(password: str, salt: str = "00000") -> str:
    """Повертає sha1-хеш від конкатенації пароля та солі."""
    if not password or not salt:
        raise ValueError("Пароль і сіль не можуть бути порожніми")
    if len(password) < MIN_PASSWORD_LENGTH:
        raise ValidationError(
            f"Пароль коротший за {MIN_PASSWORD_LENGTH} символів"
        )
    data = (password + salt).encode("utf-8")
    return hashlib.sha1(data).hexdigest()


def create_user(username, password):
    """Повертає кортеж (логін, хеш) з персональною сіллю."""
    return username, generate_hash(password, SALT)


def create_users(users_list):
    """Записує всіх користувачів у users.csv (папку створює сама)."""
    records = [create_user(name, pwd) for name, pwd in users_list]
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with open(USERS_FILE, "w", newline="", encoding="utf-8") as file:
        csv.writer(file).writerows(records)


def load_users_db():
    """Читає users.csv і повертає список кортежів (логін, хеш)."""
    with open(USERS_FILE, newline="", encoding="utf-8") as file:
        return [tuple(row) for row in csv.reader(file) if row]


def print_users_table(users_db):
    """Виводить базу користувачів у вигляді таблиці."""
    print(f"{'№':<4}{'Логін':<12}{'Хеш пароля'}")
    print("-" * 56)
    for number, (username, hash_value) in enumerate(users_db, start=1):
        print(f"{number:<4}{username:<12}{hash_value}")


def append_log(entry):
    """Додає запис у log.json (файл — це JSON-список подій)."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    events = []
    if LOG_FILE.exists():
        try:
            with open(LOG_FILE, encoding="utf-8") as file:
                events = json.load(file)
        except json.JSONDecodeError:
            events = []
    events.append(entry)
    with open(LOG_FILE, "w", encoding="utf-8") as file:
        json.dump(events, file, ensure_ascii=False, indent=4)


def log_event(func):
    """Декоратор: логує кожну спробу входу в log.json."""

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        user = args[0] if args else kwargs.get("username", "")
        result = "failure"
        try:
            success = func(*args, **kwargs)
            result = "success" if success else "failure"
            return success
        finally:
            append_log(
                {
                    "event": "login",
                    "user": user,
                    "result": result,
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "args": [],
                    "kwargs": {},
                }
            )

    return wrapper


@log_event
def login(username: str, password: str) -> bool:
    """Перевіряє логін і пароль за базою users.csv."""
    if not username or not password:
        raise ValueError("Логін і пароль не можуть бути порожніми")

    stored_hash = dict(load_users_db()).get(username)
    if stored_hash is None:
        return False

    try:
        input_hash = generate_hash(password, SALT)
    except ValidationError:
        return False
    return hmac.compare_digest(stored_hash, input_hash)


def try_login(username, password):
    """Одна спроба входу з виводом результату."""
    try:
        success = login(username, password)
        status = "УСПІХ" if success else "ВІДМОВА"
        print(f"login({username!r}, ...) -> {status}")
    except ValueError as error:
        print(f"login({username!r}, ...) -> ValueError: {error}")


def demo_hash_errors():
    """Показує винятки generate_hash."""
    cases = (("", SALT), ("short", SALT), ("GoodPass1", ""))
    for password, salt in cases:
        try:
            generate_hash(password, salt)
        except ValidationError as error:
            print(f"ValidationError: {error}")
        except ValueError as error:
            print(f"ValueError: {error}")


def main():
    """Головна функція Завдання 3."""
    print(f"Студент: {STUDENT_NAME}, варіант {VARIANT_NUMBER}")
    print("=== Завдання 3: хешування, CSV та логування ===")
    print(f"Сіль: {SALT}\n")

    try:
        create_users(users_to_register)
        print(f"Базу користувачів збережено: {USERS_FILE}\n")

        users_db = load_users_db()
        print_users_table(users_db)

        print("\nПеревірка винятків generate_hash:")
        demo_hash_errors()

        print("\nСпроби входу:")
        try_login("alice", "Alice#2024")
        try_login("alice", "WrongPass1")
        try_login("nobody", "Whatever123")
        try_login("bob", "123")
        try_login("alice", "")
    except FileNotFoundError as error:
        print(f"Файл не знайдено: {error}")
    except PermissionError as error:
        print(f"Немає прав доступу: {error}")
    except IOError as error:
        print(f"Помилка вводу-виводу: {error}")
    except ValidationError as error:
        print(f"Помилка валідації: {error}")
    except ValueError as error:
        print(f"Некоректне значення: {error}")


if __name__ == "__main__":
    main()
