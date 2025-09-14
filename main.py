#!/usr/bin/env python3
"""
Главный скрипт для запуска автотестов и утилит проекта
"""

import argparse
import subprocess
import sys
import os
import shutil
from pathlib import Path


def cleanup_allure_results():
    """Очистка папки с результатами Allure перед запуском тестов"""
    results_dir = Path("allure-results")
    if results_dir.exists():
        shutil.rmtree(results_dir)
    results_dir.mkdir(exist_ok=True)


def run_tests(test_type=None, headless=False):
    """
    Запуск тестов через pytest
    """
    cmd = ["pytest", "-v"]

    if test_type == "accordion":
        cmd.append("tests/test_accordion.py")
    elif test_type == "order":
        cmd.append("tests/test_order.py")
    else:
        cmd.append("tests/")

    if headless:
        cmd.append("--headless")

    # Добавляем генерацию Allure-отчетов
    cmd.extend(["--alluredir", "allure-results"])

    print(f"Запускаем команду: {' '.join(cmd)}")

    # Запускаем тесты и получаем результат
    result = subprocess.run(cmd)

    return result.returncode


def generate_allure_report():
    """
    Генерация Allure-отчета
    """
    # Проверяем, есть ли результаты для генерации отчета
    results_dir = Path("allure-results")
    if not results_dir.exists() or not any(results_dir.iterdir()):
        print("Нет данных для генерации отчета Allure")
        return 1

    print("Генерируем Allure-отчет...")
    result = subprocess.run([
        "allure", "generate", "allure-results",
        "-o", "allure-report", "--clean"
    ])

    if result.returncode == 0:
        print("Allure-отчет успешно сгенерирован в папке allure-report/")
        print("Для просмотра откройте файл allure-report/index.html в браузере")
    else:
        print("Ошибка при генерации Allure-отчета")

    return result.returncode


def open_allure_report():
    """
    Открытие Allure-отчета в браузере
    """
    report_dir = Path("allure-report")
    if not report_dir.exists() or not (report_dir / "index.html").exists():
        print("Отчет не найден. Сначала сгенерируйте отчет.")
        return 1

    print("Запускаем Allure-сервер...")

    # Для Windows
    if os.name == 'nt':
        os.system("allure open allure-report")
    # Для MacOS и Linux
    else:
        os.system("allure open allure-report")

    return 0


def main():
    """
    Главная функция скрипта
    """
    parser = argparse.ArgumentParser(description="Запуск автотестов для сервиса заказа самокатов")
    parser.add_argument("--test-type", choices=["all", "accordion", "order"], default="all",
                        help="Тип тестов для запуска: все, только аккордеон, только заказы")
    parser.add_argument("--headless", action="store_true",
                        help="Запуск в безголовом режиме")
    parser.add_argument("--no-report", action="store_true",
                        help="Не генерировать отчет после тестов")
    parser.add_argument("--open-report", action="store_true", default=True,
                        help="Автоматически открывать Allure-отчет после тестов")
    parser.add_argument("--clean", action="store_true",
                        help="Очистить результаты перед запуском")

    args = parser.parse_args()

    # Очищаем результаты перед запуском, если нужно
    if args.clean:
        cleanup_allure_results()

    # Запускаем тесты
    exit_code = run_tests(args.test_type, args.headless)

    # Генерируем отчет если не отключено
    if not args.no_report:
        report_code = generate_allure_report()

        # Всегда открываем отчет если не указано обратное
        if args.open_report and report_code == 0:
            open_allure_report()

    sys.exit(exit_code)


if __name__ == "__main__":
    main()