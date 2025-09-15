from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class BasePage:
    def __init__(self, driver):
        self.driver = driver

    def wait_for_element(self, locator, timeout=10):
        return WebDriverWait(self.driver, timeout).until(
            EC.visibility_of_element_located(locator)
        )

    def click_element(self, locator):
        element = self.wait_for_element(locator)
        element.click()

    def get_text(self, locator):
        element = self.wait_for_element(locator)
        return element.text

    def input_text(self, locator, text):
        element = self.wait_for_element(locator)
        element.clear()
        element.send_keys(text)

    def is_element_visible(self, locator, timeout=5):
        try:
            self.wait_for_element(locator, timeout)
            return True
        except:
            return False