"""Точка входа приложения.

Запуск:
    python -m task_tracker.main [--data FILE]
    python -m task_tracker [--data FILE]
"""
import argparse
import sys
from task_tracker.cli import run_cli


def parse_args(args: list[str] | None = None) -> argparse.Namespace:
    """Разобрать аргументы командной строки.

    Аргументы:
        --data FILE: путь к файлу данных (по умолчанию data.json)

    Args:
        args: список аргументов (None = sys.argv[1:])

    Returns:
        argparse.Namespace с полем data
    """
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", default="data.json")
    return parser.parse_args(args)

def main() -> None:
    """Главная функция: парсинг аргументов → запуск CLI."""
    try:
        args = parse_args()
        run_cli(args.data) 
    except Exception as e:
        print(f"Ошибка: {e}")
        sys.exit(1)



if __name__ == "__main__":
    main()
