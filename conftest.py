import pytest
import allure
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, TimeoutException, WebDriverException


def pytest_addoption(parser):
    parser.addoption("--headless", action="store_true", default=False, help="Run in headless mode")
    parser.addoption("--timeout", action="store", default=15, type=int, help="Default timeout for waits")
    parser.addoption("--browser", action="store", default="chrome", help="Browser to use for tests")


@pytest.fixture(scope='function')
def driver(request):
    # Получаем настройки из командной строки
    headless = request.config.getoption("--headless")
    timeout = request.config.getoption("--timeout")
    browser = request.config.getoption("--browser")

    # Настраиваем опции браузера
    if browser == "chrome":
        chrome_options = Options()
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument('--start-maximized')
        chrome_options.add_argument('--disable-notifications')
        chrome_options.add_argument('--disable-popup-blocking')
        chrome_options.add_argument('--disable-infobars')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--disable-extensions')
        chrome_options.add_argument('--disable-web-security')
        chrome_options.add_argument('--allow-running-insecure-content')
        chrome_options.add_argument('--ignore-certificate-errors')

        if headless:
            chrome_options.add_argument('--headless=new')  # Новый headless режим

        driver = webdriver.Chrome(options=chrome_options)
    else:
        raise ValueError(f"Unsupported browser: {browser}")

    # Устанавливаем неявное ожидание
    driver.implicitly_wait(10)

    try:
        # Открываем главную страницу
        driver.get('https://qa-scooter.praktikum-services.ru/')

        # Ждем загрузки страницы
        WebDriverWait(driver, timeout).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )

        # Закрываем куки-баннер с явным ожиданием
        try:
            cookie_button = WebDriverWait(driver, timeout).until(
                EC.element_to_be_clickable((By.ID, "rcc-confirm-button"))
            )
            # Прокручиваем к кнопке, если она не видна
            driver.execute_script("arguments[0].scrollIntoView(true);", cookie_button)
            time.sleep(0.5)

            # Пробуем разные методы клика
            try:
                cookie_button.click()
            except:
                driver.execute_script("arguments[0].click();", cookie_button)

            print("✓ Куки-баннер закрыт")
        except (TimeoutException, NoSuchElementException):
            print("✗ Куки-баннер не найден или не может быть закрыт")
        except Exception as e:
            print(f"Неожиданная ошибка при закрытии куки-баннера: {e}")

        # Делаем скриншот успешной инициализации
        allure.attach(
            driver.get_screenshot_as_png(),
            name="page_loaded",
            attachment_type=allure.attachment_type.PNG
        )

        yield driver

    except WebDriverException as e:
        # Ловим исключения WebDriver и делаем скриншот
        allure.attach(
            driver.get_screenshot_as_png(),
            name="setup_failure",
            attachment_type=allure.attachment_type.PNG
        )
        raise Exception(f"Ошибка при инициализации драйвера: {e}")

    finally:
        # Всегда закрываем драйвер, даже если тест упал
        try:
            # Делаем финальный скриншот перед закрытием
            if hasattr(pytest, 'test_failed') and pytest.test_failed:
                allure.attach(
                    driver.get_screenshot_as_png(),
                    name="final_screenshot",
                    attachment_type=allure.attachment_type.PNG
                )

            driver.quit()
            print("✓ Драйвер закрыт")
        except Exception as e:
            print(f"Ошибка при закрытии драйвера: {e}")


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    # Хук для определения упавших тестов
    outcome = yield
    result = outcome.get_result()

    # Устанавливаем флаг для фикстуры driver
    if result.when == "call" and result.failed:
        pytest.test_failed = True

        # Делаем скриншот при падении теста
        try:
            # Получаем драйвер из фикстуры, если она есть
            if 'driver' in item.funcargs:
                driver = item.funcargs['driver']
                allure.attach(
                    driver.get_screenshot_as_png(),
                    name=f"screenshot_on_failure_{item.name}",
                    attachment_type=allure.attachment_type.PNG
                )

                # Также сохраняем HTML страницы для отладки
                try:
                    page_html = driver.page_source
                    allure.attach(
                        page_html,
                        name=f"page_html_{item.name}",
                        attachment_type=allure.attachment_type.HTML
                    )
                except Exception as e:
                    print(f"Не удалось сохранить HTML страницы: {e}")

        except Exception as e:
            print(f"Не удалось сделать скриншот при падении теста: {e}")
    else:
        pytest.test_failed = False


@pytest.fixture(autouse=True)
def skip_if_headless(request):
    """Пропускает тесты, которые не должны запускаться в headless режиме"""
    if request.config.getoption("--headless"):
        if request.node.get_closest_marker("skip_headless"):
            pytest.skip("Тест пропущен в headless режиме")


def pytest_configure(config):
    """Настройка pytest при запуске"""
    # Добавляем пользовательские маркеры
    config.addinivalue_line(
        "markers", "skip_headless: пропустить тест в headless режиме"
    )


def pytest_sessionfinish(session, exitstatus):
    """Действия после завершения всех тестов"""
    print(f"\nСессия тестирования завершена с кодом: {exitstatus}")