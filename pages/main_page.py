from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from .base_page import BasePage
import time


class MainPage(BasePage):
    # Локаторы для аккордеона
    ACCORDION_HEADING = (By.ID, "accordion__heading-{}")  # {} будет заменено на индекс
    ACCORDION_PANEL = (By.ID, "accordion__panel-{}")  # {} будет заменено на индекс

    # Локаторы для кнопок заказа
    ORDER_BUTTON_TOP = (By.XPATH, "//div[@class='Header_Nav__AGCXC']/button[text()='Заказать']")
    ORDER_BUTTON_BOTTOM = (By.XPATH, "//div[@class='Home_FinishButton__1_cWm']/button[text()='Заказать']")

    # Локаторы для логотипов
    SCOOTER_LOGO = (By.CLASS_NAME, "Header_LogoScooter__3lsAR")
    YANDEX_LOGO = (By.CLASS_NAME, "Header_LogoYandex__3TSOI")

    # Локатор для куки-баннера
    COOKIE_BANNER = (By.ID, "rcc-confirm-button")

    def close_cookie_banner(self):
        """Закрывает куки-баннер, если он присутствует на странице."""
        try:
            cookie_button = WebDriverWait(self.driver, 5).until(
                EC.element_to_be_clickable(self.COOKIE_BANNER)
            )
            cookie_button.click()
            print("✓ Куки-баннер закрыт")
        except:
            print("✗ Куки-баннер не найден или не может быть закрыт")

    def scroll_to_element(self, element):
        """Прокручивает страницу до указанного элемента."""
        self.driver.execute_script("arguments[0].scrollIntoView(true);", element)
        time.sleep(0.5)  # Небольшая пауза для завершения прокрутки

    def scroll_to_bottom(self):
        """Прокручивает страницу до нижней части."""
        self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(1)  # Пауза для завершения прокрутки

    def click_accordion_heading(self, index):
        """Кликает на вопрос аккордеона с указанным индексом, предварительно прокручивая к нему."""
        locator = (self.ACCORDION_HEADING[0], self.ACCORDION_HEADING[1].format(index))
        question_element = WebDriverWait(self.driver, 15).until(
            EC.element_to_be_clickable(locator)
        )
        # Прокручиваем к элементу
        self.scroll_to_element(question_element)
        # Кликаем с помощью JavaScript для избежания перехвата клика
        self.driver.execute_script("arguments[0].click();", question_element)
        time.sleep(0.5)  # Пауза для анимации

    def get_accordion_panel_text(self, index):
        """Возвращает текст ответа аккордеона с указанным индексом."""
        locator = (self.ACCORDION_PANEL[0], self.ACCORDION_PANEL[1].format(index))
        answer_element = WebDriverWait(self.driver, 10).until(
            EC.visibility_of_element_located(locator)
        )
        return answer_element.text

    def click_order_button_top(self):
        """Кликает на верхнюю кнопку 'Заказать'."""
        self.click_element(self.ORDER_BUTTON_TOP)

    def click_order_button_bottom(self):
        """Кликает на нижнюю кнопку 'Заказать', предварительно прокручивая к ней."""
        self.scroll_to_bottom()  # Прокручиваем к нижней части страницы
        self.click_element(self.ORDER_BUTTON_BOTTOM)

    def click_scooter_logo(self):
        """Кликает на логотип Самоката."""
        self.click_element(self.SCOOTER_LOGO)

    def click_yandex_logo(self):
        """Кликает на логотип Яндекса."""
        self.click_element(self.YANDEX_LOGO)