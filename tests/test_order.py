import pytest
import allure
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from pages.main_page import MainPage
from pages.order_page import OrderPage
from data.test_data import OrderData


@allure.feature('Оформление заказа самоката')
@allure.story('Полный флоу оформления заказа')
class TestOrder:
    @pytest.mark.parametrize('order_button', ['top', 'bottom'])
    @pytest.mark.parametrize('order_data,data_name', [
        (OrderData.data_set_1, "Данные 1: Иван Иванов"),
        (OrderData.data_set_2, "Данные 2: Мария Петрова")
    ])
    @allure.title('Оформление заказа через {order_button} кнопку ({data_name})')
    @allure.severity(allure.severity_level.CRITICAL)
    def test_order_flow(self, driver, order_button, order_data, data_name):
        """
        Полный тест оформления заказа самоката через разные точки входа
        с различными наборами данных
        """
        main_page = MainPage(driver)

        with allure.step(f"Нажимаем на кнопку 'Заказать' ({order_button})"):
            if order_button == 'top':
                main_page.click_order_button_top()
            else:
                main_page.click_order_button_bottom()

        order_page = OrderPage(driver)

        with allure.step("Заполняем первую часть формы заказа"):
            order_page.fill_first_part_form(order_data)
            allure.attach(
                driver.get_screenshot_as_png(),
                name="after_first_part",
                attachment_type=allure.attachment_type.PNG
            )

        with allure.step("Заполняем вторую часть формы заказа"):
            order_page.fill_second_part_form(order_data)
            allure.attach(
                driver.get_screenshot_as_png(),
                name="after_second_part",
                attachment_type=allure.attachment_type.PNG
            )

        with allure.step("Подтверждаем заказ"):
            order_page.confirm_order()

        with allure.step("Проверяем успешное оформление заказа"):
            assert order_page.is_order_successful(), "Заказ не был успешно оформлен"
            success_message = order_page.get_success_message()
            allure.attach(
                driver.get_screenshot_as_png(),
                name="order_success",
                attachment_type=allure.attachment_type.PNG
            )

    @allure.title('Проверка перехода на главную страницу по логотипу Самоката')
    @allure.severity(allure.severity_level.MINOR)
    def test_scooter_logo_redirect(self, driver):
        """
        Тест проверяет переход на главную страницу при клике на логотип Самоката
        """
        main_page = MainPage(driver)

        with allure.step("Кликаем на логотип Самоката"):
            main_page.click_scooter_logo()

        with allure.step("Проверяем, что перешли на главную страницу"):
            assert driver.current_url == 'https://qa-scooter.praktikum-services.ru/'
            allure.attach(
                driver.get_screenshot_as_png(),
                name="scooter_logo_redirect",
                attachment_type=allure.attachment_type.PNG
            )

    @allure.title('Проверка перехода на Дзен по логотипу Яндекса')
    @allure.severity(allure.severity_level.MINOR)
    def test_yandex_logo_redirect(self, driver):
        """
        Тест проверяет переход на Дзен при клике на логотип Яндекса
        """
        main_page = MainPage(driver)

        with allure.step("Кликаем на логотип Яндекса"):
            main_page.click_yandex_logo()

        with allure.step("Ожидаем открытия новой вкладки"):
            WebDriverWait(driver, 10).until(EC.number_of_windows_to_be(2))
            driver.switch_to.window(driver.window_handles[1])

        with allure.step("Проверяем, что открылась страница Дзен"):
            WebDriverWait(driver, 10).until(EC.url_contains('dzen.ru'))
            assert 'dzen.ru' in driver.current_url
            allure.attach(
                driver.get_screenshot_as_png(),
                name="yandex_logo_redirect",
                attachment_type=allure.attachment_type.PNG
            )

        # Закрываем вкладку Дзена и возвращаемся на исходную
        driver.close()
        driver.switch_to.window(driver.window_handles[0])