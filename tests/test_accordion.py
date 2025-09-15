import pytest
import allure
import time
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By


@allure.feature('Аккордеон "Вопросы о важном"')
@allure.story('Проверка раскрытия текста при клике на вопросы')
class TestAccordion:

    def scroll_to_element(self, driver, element):
        """Прокрутка к элементу с помощью JavaScript"""
        driver.execute_script("arguments[0].scrollIntoView(true);", element)
        time.sleep(0.5)  # Небольшая пауза для завершения прокрутки

    def scroll_to_bottom(self, driver):
        """Прокрутка до нижней части страницы"""
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(1)  # Пауза для завершения прокрутки

    @pytest.mark.parametrize('index,question,expected_text', [
        (0, 'Сколько это стоит? И как оплатить?',
         'Сутки — 400 рублей. Оплата курьеру — наличными или картой.'),
        (1, 'Хочу сразу несколько самокатов! Так можно?',
         'Пока что у нас так: один заказ — один самокат. Если хотите покататься с друзьями, можете просто сделать несколько заказов — один за другим.'),
        (2, 'Как рассчитывается время аренды?',
         'Допустим, вы оформляете заказ на 8 мая. Мы привозим самокат 8 мая в течение дня. Отсчёт времени аренды начинается с момента, когда вы оплатите заказ курьеру. Если мы привезли самокат 8 мая в 20:30, суточная аренда закончится 9 мая в 20:30.'),
        (3, 'Можно ли заказать самокат прямо на сегодня?',
         'Только начиная с завтрашнего дня. Но скоро станем расторопнее.'),
        (4, 'Можно ли продлить заказ или вернуть самокат раньше?',
         'Пока что нет! Но если что-то срочное — всегда можно позвонить в поддержку по красивому номеру 1010.'),
        (5, 'Вы привозите зарядку вместе с самокатом?',
         'Самокат приезжает к вам с полной зарядкой. Этого хватает на восемь суток — даже если будете кататься без передышек и во сне. Зарядка не понадобится.'),
        (6, 'Можно ли отменить заказ?',
         'Да, пока самокат не привезли. Штрафа не будет, объяснительной записки тоже не попросим. Все же свои.'),
        (7, 'Я жизу за МКАДом, привезёте?',
         'Да, обязательно. Всем самокатов! И Москве, и Московской области.')
    ])
    @allure.title('Проверка вопроса: {question}')
    @allure.severity(allure.severity_level.NORMAL)
    def test_accordion_item(self, driver, index, question, expected_text):
        """
        Тест проверяет раскрытие текста при клике на вопрос в аккордеоне
        """
        # Прокручиваем к разделу аккордеона
        with allure.step("Прокручиваем к разделу аккордеона"):
            self.scroll_to_bottom(driver)

        with allure.step(f"Кликаем на вопрос №{index}: '{question}'"):
            question_locator = (By.ID, f"accordion__heading-{index}")

            # Ждем, пока элемент станет кликабельным
            question_element = WebDriverWait(driver, 15).until(
                EC.element_to_be_clickable(question_locator)
            )

            # Дополнительная прокрутка к конкретному элементу
            self.scroll_to_element(driver, question_element)

            # Кликаем с помощью JavaScript для избежания перехвата клика
            driver.execute_script("arguments[0].click();", question_element)

            # Небольшая пауза для анимации
            time.sleep(0.5)

        with allure.step("Проверяем, что отобразился соответствующий текст"):
            answer_locator = (By.ID, f"accordion__panel-{index}")

            # Ждем, пока ответ станет видимым
            answer_element = WebDriverWait(driver, 10).until(
                EC.visibility_of_element_located(answer_locator)
            )

            # Получаем текст ответа
            actual_text = answer_element.text

            # Проверяем соответствие текста
            assert actual_text == expected_text, \
                f"Ожидаемый текст: {expected_text}, Фактический текст: {actual_text}"

            # Добавляем скриншот ответа в отчет
            allure.attach(
                driver.get_screenshot_as_png(),
                name=f"accordion_answer_{index}",
                attachment_type=allure.attachment_type.PNG
            )

        with allure.step(f"Проверка завершена для вопроса: '{question}'"):
            # Дополнительная информация для отчета
            allure.attach(
                f"Вопрос: {question}\nОтвет: {actual_text}",
                name=f"question_{index}_details",
                attachment_type=allure.attachment_type.TEXT
            )