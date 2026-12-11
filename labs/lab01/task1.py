"""Завдання 1: комплексний аналізатор надійності паролів."""

import random

from shared.student import STUDENT_NAME, VARIANT_NUMBER

PASSWORDS = [
    "UserPass1!",
    "temp",
    "Cyber$ecur1ty",
    "guest",
    "P0w3rful@Pass",
    "login",
    "Defens3#2023",
    "abc123",
    "Elit3@Secur",
    "demo",
]
CRITERIA = {
    "min_length": 9,
    "require_digits": True,
    "require_upper": True,
    "require_special": True,
}
FORBIDDEN_PASSWORDS = {"temp", "guest", "login", "demo", "abc123", "user"}


def add_random_duplicates(passwords, count=3):
    """Додає в кінець списку дублікати трьох випадкових паролів."""
    result = list(passwords)
    indexes = random.sample(range(len(passwords)), count)
    for index in indexes:
        result.append(passwords[index])
    return result, indexes


def has_digit(password):
    """Чи є в паролі хоча б одна цифра."""
    return any(char.isdigit() for char in password)


def has_upper(password):
    """Чи є в паролі хоча б одна велика літера."""
    return any(char.isupper() for char in password)


def has_lower(password):
    """Чи є в паролі хоча б одна мала літера."""
    return any(char.islower() for char in password)


def has_special(password):
    """Чи є в паролі хоча б один спеціальний символ."""
    return any(not char.isalnum() for char in password)


def evaluate_password(password, all_passwords, criteria, forbidden):
    """Повертає рівень надійності пароля."""
    min_length = criteria["min_length"]

    if password in forbidden or len(password) < min_length:
        return "Заборонений"

    all_required = (
        (not criteria["require_digits"] or has_digit(password))
        and (not criteria["require_upper"] or has_upper(password))
        and (not criteria["require_special"] or has_special(password))
    )

    if all_required:
        is_long = len(password) >= min_length + 4
        is_unique = all_passwords.count(password) == 1
        if is_long and is_unique:
            return "Дуже сильний"
        return "Сильний"

    groups_count = sum(
        [
            has_digit(password),
            has_upper(password),
            has_lower(password),
            has_special(password),
        ]
    )
    if groups_count >= 2:
        return "Середній"
    return "Слабкий"


def print_table(rows):
    """Виводить результати у вигляді таблиці."""
    header = f"{'№':<4}{'Пароль':<20}{'Довжина':<10}{'Рівень'}"
    print(header)
    print("-" * 50)
    for number, (password, level) in enumerate(rows, start=1):
        print(f"{number:<4}{password:<20}{len(password):<10}{level}")


def run_task1():
    """Запускає Завдання 1."""
    print(f"Студент: {STUDENT_NAME}, варіант {VARIANT_NUMBER}")
    print("=== Завдання 1: аналіз надійності паролів ===")

    all_passwords, indexes = add_random_duplicates(PASSWORDS)
    print(f"Продубльовано паролі з індексами: {indexes}\n")

    rows = []
    for password in all_passwords:
        level = evaluate_password(
            password, all_passwords, CRITERIA, FORBIDDEN_PASSWORDS
        )
        rows.append((password, level))

    print_table(rows)


if __name__ == "__main__":
    run_task1()
