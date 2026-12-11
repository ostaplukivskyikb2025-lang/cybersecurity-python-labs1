"""Головний файл: демонстрація всіх завдань лабораторної №1."""

from labs.lab01.task1 import run_task1
from labs.lab01.task2 import run_task2
from labs.lab01.task3 import main as run_task3


def main():
    """Запускає всі три завдання по черзі."""
    run_task1()
    print()
    run_task2()
    print()
    run_task3()


if __name__ == "__main__":
    main()
