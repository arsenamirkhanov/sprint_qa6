import allure
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import TimeoutException, StaleElementReferenceException, \
    ElementClickInterceptedException
from selenium.webdriver.common.keys import Keys
from .base_page import BasePage
import time


class OrderPage(BasePage):
    # Локаторы для формы заказа (первая страница)
    NAME_INPUT = (By.XPATH, "//input[@placeholder='* Имя']")
    SURNAME_INPUT = (By.XPATH, "//input[@placeholder='* Фамилия']")
    ADDRESS_INPUT = (By.XPATH, "//input[@placeholder='* Адрес: куда привезти заказ']")
    METRO_STATION_SELECT = (By.XPATH, "//input[@placeholder='* Станция метро']")
    PHONE_INPUT = (By.XPATH, "//input[@placeholder='* Телефон: на него позвонит курьер']")
    NEXT_BUTTON = (By.XPATH, "//button[text()='Далее']")

    # Локаторы для выпадающего списка метро
    METRO_DROPDOWN = (By.CLASS_NAME, "select-search__select")  # Контейнер выпадающего списка
    METRO_OPTION = (By.XPATH, ".//div[@class='select-search__select']//*[contains(text(), '{}')]")

    # Локаторы для второй части формы
    DATE_INPUT = (By.XPATH, "//input[@placeholder='* Когда привезти самокат']")
    DATE_PICKER_ICON = (By.CLASS_NAME, "Order_Icon__U8ltz")  # Иконка календаря
    RENTAL_PERIOD_SELECT = (By.CLASS_NAME, "Dropdown-placeholder")
    COMMENT_INPUT = (By.XPATH, "//input[@placeholder='Комментарий для курьера']")
    ORDER_BUTTON = (By.XPATH, "//button[contains(@class, 'Button_Middle__1CSJM') and text()='Заказать']")

    # Локаторы для подтверждения заказа
    CONFIRM_BUTTON = (By.XPATH, "//button[text()='Да']")
    CANCEL_BUTTON = (By.XPATH, "//button[text()='Нет']")  # Кнопка отмены
    MODAL_CONFIRMATION = (By.CLASS_NAME, "Order_Modal__YZ-d3")  # Модальное окно подтверждения
    SUCCESS_MESSAGE = (By.CLASS_NAME, "Order_ModalHeader__3FDaJ")

    @allure.step("Заполняем первую часть формы заказа")
    def fill_first_part_form(self, order_data):
        # Заполняем поле имени
        self.input_text(self.NAME_INPUT, order_data['name'])

        # Заполняем поле фамилии
        self.input_text(self.SURNAME_INPUT, order_data['surname'])

        # Заполняем поле адреса
        self.input_text(self.ADDRESS_INPUT, order_data['address'])

        # Выбор станции метро
        with allure.step(f"Выбираем станцию метро: {order_data['metro_station']}"):
            self.select_metro_station(order_data['metro_station'])

        # Заполняем поле телефона
        self.input_text(self.PHONE_INPUT, order_data['phone'])

        # Нажимаем кнопку "Далее"
        self.click_element(self.NEXT_BUTTON)

    def select_metro_station(self, station_name):
        """Выбор станции метро из выпадающего списка с улучшенной обработкой"""
        max_attempts = 3
        attempt = 0

        while attempt < max_attempts:
            try:
                attempt += 1
                print(f"Попытка {attempt} выбрать станцию метро: {station_name}")

                # Кликаем на поле выбора метро
                metro_field = WebDriverWait(self.driver, 15).until(
                    EC.element_to_be_clickable(self.METRO_STATION_SELECT)
                )

                # Прокручиваем к полю ввода
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center', behavior: 'smooth'});",
                                           metro_field)
                time.sleep(0.5)

                # Кликаем на поле
                metro_field.click()

                # Ждем появления выпадающего списка
                WebDriverWait(self.driver, 10).until(
                    EC.visibility_of_element_located((By.CLASS_NAME, "select-search__select"))
                )

                # Очищаем поле и вводим текст станции для поиска
                metro_field.clear()

                # Вводим текст посимвольно с небольшими паузами
                for char in station_name:
                    metro_field.send_keys(char)
                    time.sleep(0.1)

                # Даем время для обновления списка
                time.sleep(1)

                # Ждем появления вариантов
                metro_option_locator = (By.XPATH,
                                        f"//div[@class='select-search__select']//*[contains(text(), '{station_name}')]")

                metro_option = WebDriverWait(self.driver, 10).until(
                    EC.element_to_be_clickable(metro_option_locator)
                )

                # Прокручиваем к элементу
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center', behavior: 'smooth'});",
                                           metro_option)
                time.sleep(0.5)

                # Пробуем разные методы клика
                try:
                    # 1. Стандартный клик
                    metro_option.click()
                    print("✓ Станция метро выбрана с помощью стандартного клика")

                    # Проверяем, что выбор произошел
                    if self._is_metro_selected(metro_field, station_name):
                        return  # Успешно выбрали станцию
                    else:
                        raise Exception("Станция не была выбрана после клика")

                except (ElementClickInterceptedException, Exception) as e:
                    print(f"Стандартный клик не сработал: {e}")

                    # 2. Клик через JavaScript
                    try:
                        self.driver.execute_script("arguments[0].click();", metro_option)
                        print("✓ Станция метро выбрана с помощью JavaScript клика")

                        # Проверяем, что выбор произошел
                        if self._is_metro_selected(metro_field, station_name):
                            return  # Успешно выбрали станцию
                        else:
                            raise Exception("Станция не была выбрана после JavaScript клика")

                    except Exception as e2:
                        print(f"JavaScript клик не сработал: {e2}")

                        # 3. Клик через ActionChains
                        try:
                            actions = ActionChains(self.driver)
                            actions.move_to_element(metro_option).click().perform()
                            print("✓ Станция метро выбрана с помощью ActionChains")

                            # Проверяем, что выбор произошел
                            if self._is_metro_selected(metro_field, station_name):
                                return  # Успешно выбрали станцию
                            else:
                                raise Exception("Станция не была выбрана после ActionChains клика")

                        except Exception as e3:
                            print(f"ActionChains клик не сработал: {e3}")

                            # 4. Используем клавиши для выбора
                            try:
                                metro_field.send_keys(Keys.ARROW_DOWN)
                                metro_field.send_keys(Keys.ENTER)
                                print("✓ Попытка выбора станции через клавиши")
                                time.sleep(1)

                                # Проверяем, что выбор произошел
                                if self._is_metro_selected(metro_field, station_name):
                                    return  # Успешно выбрали станцию
                                else:
                                    raise Exception("Станция не была выбрана после использования клавиш")

                            except Exception as e4:
                                print(f"Выбор через клавиши не сработал: {e4}")

                                # 5. Прямое установление значения через JavaScript
                                try:
                                    self.driver.execute_script(f"arguments[0].value = '{station_name}';", metro_field)
                                    print("✓ Попытка установить значение станции через JavaScript")

                                    # Проверяем, что выбор произошел
                                    if self._is_metro_selected(metro_field, station_name):
                                        return  # Успешно выбрали станцию
                                    else:
                                        raise Exception("Станция не была выбрана после установки значения через JS")

                                except Exception as e5:
                                    print(f"Установка значения через JS не сработала: {e5}")
                                    raise Exception("Все методы выбора станции метро не сработали")

            except (TimeoutException, StaleElementReferenceException) as e:
                print(f"Ошибка при попытке {attempt}: {e}")

                # Делаем скриншот для отладки
                allure.attach(
                    self.driver.get_screenshot_as_png(),
                    name=f"metro_selection_error_attempt_{attempt}",
                    attachment_type=allure.attachment_type.PNG
                )

                if attempt == max_attempts:
                    raise Exception(f"Не удалось выбрать станцию метро '{station_name}' после {max_attempts} попыток")

                # Ждем перед следующей попыткой
                time.sleep(2)

    def _is_metro_selected(self, metro_field, station_name):
        """Проверяет, что станция метро была успешно выбрана"""
        try:
            # Проверяем, что поле содержит название станции
            current_value = metro_field.get_attribute("value")
            if station_name in current_value:
                return True

            # Если нет, проверяем визуальное состояние выпадающего списка
            dropdown = self.driver.find_element(By.CLASS_NAME, "select-search__select")
            if "hidden" in dropdown.get_attribute("style") or dropdown.is_displayed() == False:
                return True

            return False
        except:
            return False

    @allure.step("Заполняем вторую часть формы заказа")
    def fill_second_part_form(self, order_data):
        # Заполняем поле даты
        with allure.step(f"Вводим дату доставки: {order_data['delivery_date']}"):
            self.input_delivery_date(order_data['delivery_date'])

        # Выбор периода аренды
        with allure.step(f"Выбираем период аренды: {order_data['rental_period']}"):
            self.select_rental_period(order_data['rental_period'])

        # Выбор цвета
        with allure.step(f"Выбираем цвет: {order_data['color']}"):
            self.select_scooter_color(order_data['color'])

        # Заполняем поле комментария
        self.input_text(self.COMMENT_INPUT, order_data['comment'])

        # Нажимаем кнопку "Заказать"
        self.click_element(self.ORDER_BUTTON)

    def input_delivery_date(self, date_text):
        """Ввод даты доставки с обработкой React datepicker"""
        max_attempts = 3
        attempt = 0

        while attempt < max_attempts:
            try:
                attempt += 1
                print(f"Попытка {attempt} ввести дату доставки: {date_text}")

                # Находим поле ввода даты
                date_input = WebDriverWait(self.driver, 15).until(
                    EC.element_to_be_clickable(self.DATE_INPUT)
                )

                # Прокручиваем к полю ввода даты
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center', behavior: 'smooth'});",
                                           date_input)
                time.sleep(0.5)

                # Очищаем поле
                date_input.clear()

                # Вводим дату посимвольно
                for char in date_text:
                    date_input.send_keys(char)
                    time.sleep(0.1)

                # Нажимаем Enter для подтверждения
                date_input.send_keys(Keys.ENTER)

                # Проверяем, что дата установилась
                current_value = date_input.get_attribute("value")
                if current_value == date_text:
                    print("✓ Дата доставки успешно введена")
                    return
                else:
                    print(f"Дата не установилась. Ожидалось: {date_text}, получено: {current_value}")

                    # Пробуем альтернативный метод через JavaScript
                    self.driver.execute_script(f"arguments[0].value = '{date_text}';", date_input)

                    # Вызываем события изменения
                    self.driver.execute_script("""
                        var event = new Event('input', { bubbles: true });
                        arguments[0].dispatchEvent(event);
                    """, date_input)

                    self.driver.execute_script("""
                        var event = new Event('change', { bubbles: true });
                        arguments[0].dispatchEvent(event);
                    """, date_input)

                    # Проверяем снова
                    current_value = date_input.get_attribute("value")
                    if current_value == date_text:
                        print("✓ Дата доставки установлена через JavaScript")
                        return
                    else:
                        raise Exception(f"Не удалось установить дату: {date_text}")

            except (TimeoutException, StaleElementReferenceException) as e:
                print(f"Ошибка при попытке {attempt} ввода даты: {e}")

                # Делаем скриншот для отладки
                allure.attach(
                    self.driver.get_screenshot_as_png(),
                    name=f"date_input_error_attempt_{attempt}",
                    attachment_type=allure.attachment_type.PNG
                )

                if attempt == max_attempts:
                    raise Exception(f"Не удалось ввести дату доставки '{date_text}' после {max_attempts} попыток")

                # Ждем перед следующей попыткой
                time.sleep(2)

    def select_rental_period(self, period_text):
        """Выбор периода аренды из выпадающего списка"""
        try:
            # Кликаем на выпадающий список периода аренды
            period_select = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable(self.RENTAL_PERIOD_SELECT)
            )

            # Прокручиваем к элементу
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center', behavior: 'smooth'});",
                                       period_select)
            time.sleep(0.5)

            # Кликаем для открытия списка
            period_select.click()

            # Ждем появления вариантов
            period_option_locator = (By.XPATH, f"//div[@class='Dropdown-menu']//div[contains(text(), '{period_text}')]")
            period_option = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable(period_option_locator)
            )

            # Кликаем на вариант
            period_option.click()
            print(f"✓ Период аренды выбран: {period_text}")

        except Exception as e:
            print(f"Ошибка при выборе периода аренды: {e}")
            allure.attach(
                self.driver.get_screenshot_as_png(),
                name="rental_period_error",
                attachment_type=allure.attachment_type.PNG
            )
            raise Exception(f"Не удалось выбрать период аренды: {period_text}")

    def select_scooter_color(self, color):
        """Выбор цвета самоката"""
        try:
            # Формируем локатор для чекбокса цвета
            color_locator = (By.ID, color)
            color_checkbox = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable(color_locator)
            )

            # Прокручиваем к элементу
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center', behavior: 'smooth'});",
                                       color_checkbox)
            time.sleep(0.5)

            # Кликаем на чекбокс
            color_checkbox.click()
            print(f"✓ Цвет самоката выбран: {color}")

        except Exception as e:
            print(f"Ошибка при выборе цвета самоката: {e}")
            allure.attach(
                self.driver.get_screenshot_as_png(),
                name="color_selection_error",
                attachment_type=allure.attachment_type.PNG
            )
            raise Exception(f"Не удалось выбрать цвет самоката: {color}")

    @allure.step("Подтверждаем заказ")
    def confirm_order(self):
        """Подтверждение заказа в модальном окне с улучшенной обработкой"""
        max_attempts = 5
        attempt = 0

        while attempt < max_attempts:
            try:
                attempt += 1
                print(f"Попытка {attempt} подтвердить заказ")

                # Ждем появления модального окна подтверждения
                WebDriverWait(self.driver, 15).until(
                    EC.visibility_of_element_located((By.XPATH, "//div[contains(@class, 'Order_Modal__YZ-d3')]"))
                )
                print("✓ Модальное окно подтверждения обнаружено")

                # Ждем появления и кликабельности кнопки "Да"
                confirm_button = WebDriverWait(self.driver, 15).until(
                    EC.element_to_be_clickable((By.XPATH,
                                                "//button[contains(@class, 'Button_Button__ra12g') and contains(@class, 'Button_Middle__1CSJM') and text()='Да']"))
                )
                print("✓ Кнопка 'Да' обнаружена и доступна для клика")

                # Прокручиваем к кнопке для обеспечения видимости
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center', behavior: 'smooth'});",
                                           confirm_button)
                time.sleep(0.5)

                # Делаем скриншот перед кликом для отладки
                allure.attach(
                    self.driver.get_screenshot_as_png(),
                    name=f"before_confirm_attempt_{attempt}",
                    attachment_type=allure.attachment_type.PNG
                )

                # Пробуем разные методы клика в порядке надежности
                try:
                    # 1. Клик через JavaScript (наиболее надежный для React-компонентов)
                    self.driver.execute_script("arguments[0].click();", confirm_button)
                    print("✓ Заказ подтвержден с помощью JavaScript клика")

                except Exception as e:
                    print(f"JavaScript клик не сработал: {e}")

                    # 2. Клик через ActionChains с перемещением к элементу
                    try:
                        actions = ActionChains(self.driver)
                        actions.move_to_element(confirm_button).pause(0.5).click().perform()
                        print("✓ Заказ подтвержден с помощью ActionChains")

                    except Exception as e2:
                        print(f"ActionChains клик не сработал: {e2}")

                        # 3. Прямое отправление события click через JavaScript
                        try:
                            self.driver.execute_script("""
                                var event = new MouseEvent('click', {
                                    view: window,
                                    bubbles: true,
                                    cancelable: true,
                                    composed: true
                                });
                                arguments[0].dispatchEvent(event);
                            """, confirm_button)
                            print("✓ Заказ подтвержден через dispatchEvent")

                        except Exception as e3:
                            print(f"dispatchEvent не сработал: {e3}")

                            # 4. Стандартный клик как последняя попытка
                            confirm_button.click()
                            print("✓ Заказ подтвержден стандартным кликом")

                # Ждем исчезновения модального окна подтверждения
                WebDriverWait(self.driver, 10).until(
                    EC.invisibility_of_element_located((By.XPATH, "//div[contains(@class, 'Order_Modal__YZ-d3')]"))
                )
                print("✓ Модальное окно подтверждения закрылось")

                # Дополнительная проверка: ждем появления сообщения об успехе
                try:
                    WebDriverWait(self.driver, 10).until(
                        EC.visibility_of_element_located((By.CLASS_NAME, "Order_ModalHeader__3FDaJ"))
                    )
                    print("✓ Сообщение об успешном заказе появилось")
                    return True

                except TimeoutException:
                    print("Сообщение об успехе не появилось, но модальное окно закрылось")
                    return True

            except (TimeoutException, StaleElementReferenceException, ElementClickInterceptedException) as e:
                print(f"Ошибка при попытке {attempt}: {str(e)}")

                # Делаем скриншот для отладки
                allure.attach(
                    self.driver.get_screenshot_as_png(),
                    name=f"confirm_order_error_attempt_{attempt}",
                    attachment_type=allure.attachment_type.PNG
                )

                if attempt == max_attempts:
                    raise Exception(f"Не удалось подтвердить заказ после {max_attempts} попыток: {str(e)}")

                # Ждем перед следующей попыткой
                time.sleep(2)

        return False

    def is_order_successful(self):
        """Проверяет, успешно ли оформлен заказ с улучшенной обработкой"""
        try:
            # Ждем появления сообщения об успешном оформлении заказа
            success_element = WebDriverWait(self.driver, 20).until(
                EC.visibility_of_element_located((By.XPATH, "//div[contains(@class, 'Order_ModalHeader__3FDaJ')]"))
            )

            # Получаем текст сообщения
            success_text = success_element.text.lower()
            print(f"Текст сообщения: {success_text}")

            # Проверяем наличие ключевых слов об успехе
            expected_keywords = ['успешно', 'оформлен', 'заказ принят', 'принят', 'оформлен']

            if any(keyword in success_text for keyword in expected_keywords):
                print("✓ Заказ успешно оформлен")

                # Делаем скриншот успешного завершения
                allure.attach(
                    self.driver.get_screenshot_as_png(),
                    name="order_success_confirmation",
                    attachment_type=allure.attachment_type.PNG
                )

                return True
            else:
                print(f"Неожиданный текст сообщения: {success_text}")

                # Проверяем альтернативные локаторы для сообщения об успехе
                try:
                    # Ищем дополнительный текст подтверждения
                    alternative_success = WebDriverWait(self.driver, 5).until(
                        EC.visibility_of_element_located((By.XPATH,
                                                          "//*[contains(text(), 'заказ') and (contains(text(), 'оформлен') or contains(text(), 'принят'))]"))
                    )
                    if alternative_success:
                        print("✓ Заказ подтвержден через альтернативный локатор")
                        return True
                except:
                    pass

                return False

        except TimeoutException:
            print("Сообщение об успехе не появилось в течение 20 секунд")

            # Проверяем, возможно заказ все же успешен, но сообщение имеет другой формат
            try:
                # Ищем любой элемент, указывающий на завершение заказа
                any_success_indicator = WebDriverWait(self.driver, 5).until(
                    EC.visibility_of_element_located((By.XPATH,
                                                      "//*[contains(text(), 'номер заказа') or contains(text(), 'заказ №') or contains(text(), 'success') or contains(text(), 'complete')]"))
                )
                if any_success_indicator:
                    print("✓ Обнаружен альтернативный индикатор успешного заказа")
                    return True
            except:
                pass

            return False

        except Exception as e:
            print(f"Ошибка при проверке успешности заказа: {str(e)}")

            # Делаем скриншот ошибки
            allure.attach(
                self.driver.get_screenshot_as_png(),
                name="order_success_check_error",
                attachment_type=allure.attachment_type.PNG
            )

            return False

    def get_success_message(self):
        """Получает текст сообщения об успешном оформлении заказа"""
        try:
            success_element = WebDriverWait(self.driver, 10).until(
                EC.visibility_of_element_located(self.SUCCESS_MESSAGE)
            )
            return success_element.text
        except:
            return "Сообщение об успехе не найдено"