from pages.base_page import BasePage
from locators.locators import OrderFeedLocators
import allure

class OrderFeedPage(BasePage):

    def __init__(self, driver):
        super().__init__(driver)

    @allure.step('Проверить загрузку страницы ленты заказов')
    def is_order_feed_page_loaded(self):
        return self.is_visible(OrderFeedLocators.title_orders_list, timeout=5)

    @allure.step('Получить значение счетчика "Выполнено за все время"')
    def get_total_orders_count(self):
        try:
            return int(self.get_text(OrderFeedLocators.total_orders_counter))
        except:
            return 0

    @allure.step('Получить значение счетчика "Выполнено за сегодня"')
    def get_today_orders_count(self):
        try:
            return int(self.get_text(OrderFeedLocators.dayly_orders_counter))
        except:
            return 0

    @allure.step('Получить список номеров заказов в разделе "В работе"')
    def get_orders_in_progress(self):
        # гарантируем, что хотя бы один элемент присутствует
        try:
            self.wait_present(OrderFeedLocators.number_order_in_job, timeout=5)
        except:
            return []
        elements = self.find_elements(OrderFeedLocators.number_order_in_job)
        return [el.text.strip() for el in elements if el.text.strip()]

    @allure.step('Получить нормализованный список номеров заказов в разделе "В работе"')
    def get_orders_in_progress_normalized(self):
        out = []
        for t in self.get_orders_in_progress():
            try:
                out.append(str(int(t)))
            except:
                continue
        return out

    @allure.step('Нормализовать номер заказа')
    def normalize_order_number(self, order_number):
        if isinstance(order_number, str):
            try:
                return str(int(order_number))
            except:
                return order_number
        return str(order_number)

    @allure.step('Ждать обновления счетчиков')
    def wait_for_counters_update(self, initial_total, initial_today, timeout=60):
        from selenium.webdriver.support.ui import WebDriverWait
        try:
            WebDriverWait(self.driver, timeout).until(
                lambda d: self.get_total_orders_count() > initial_total or self.get_today_orders_count() > initial_today
            )
            return True
        except:
            return False

    @allure.step('Ждать появления заказа в разделе "В работе"')
    def wait_for_order_in_progress(self, order_number, timeout=60):
        from selenium.webdriver.support.ui import WebDriverWait
        normalized = self.normalize_order_number(order_number)
        try:
            WebDriverWait(self.driver, timeout).until(
                lambda d: normalized in self.get_orders_in_progress_normalized()
            )
            return True
        except:
            return False
