from pages.base_page import BasePage
from locators.locators import MainPageLocators
from data.urls import MainUrl
import allure


class MainPage(BasePage):

    def __init__(self, driver):
        super().__init__(driver)
        self.url = MainUrl.MAIN_URL

    @allure.step('Открыть главную страницу')
    def open(self):
        self.driver.get(self.url)
        self.wait_for_page_load()

    @allure.step('Кликнуть на кнопку "Конструктор"')
    def click_constructor(self):
        self.click(MainPageLocators.constructor_button)

    @allure.step('Кликнуть на кнопку "Лента заказов"')
    def click_order_feed(self):
        self.click(MainPageLocators.order_feed_button)

    @allure.step('Кликнуть на ингредиент')
    def click_ingredient(self):
        self.click(MainPageLocators.fluorescent_bun)

    @allure.step('Проверить, что модальное окно ингредиента открыто')
    def is_ingredient_modal_visible(self):
        return self.is_visible(MainPageLocators.ingredient_modal, timeout=3)

    @allure.step('Проверить, что модальное окно ингредиента закрыто')
    def is_ingredient_modal_closed(self):
        return self.is_not_visible(MainPageLocators.ingredient_modal, timeout=2)

    @allure.step('Закрыть модальное окно ингредиента')
    def close_ingredient_modal(self):
        if self.is_visible(MainPageLocators.close_ingredient_modal, timeout=2):
            self.click(MainPageLocators.close_ingredient_modal)
        else:
            self.close_modal_by_overlay()

    @allure.step('Закрыть модальное окно кликом на оверлей')
    def close_modal_by_overlay(self):
        if self.is_visible(MainPageLocators.modal_overlay, timeout=2):
            self.click(MainPageLocators.modal_overlay)


    @allure.step('Перетащить ингредиент в конструктор')
    def drag_ingredient_to_constructor(self):
        self.close_all_modals_if_present()
        # Ждём видимости ингредиента и области
        self.wait_visible(MainPageLocators.fluorescent_bun)
        self.wait_visible(MainPageLocators.constructor_drop_area)
        self.drag_and_drop(MainPageLocators.fluorescent_bun, MainPageLocators.constructor_drop_area)

    @allure.step('Получить значение счетчика ингредиента')
    def get_ingredient_counter(self):
        if self.is_visible(MainPageLocators.ingredient_counter, timeout=2):
            text = self.get_text(MainPageLocators.ingredient_counter)
            try:
                return int(text)
            except:
                return 0
        return 0

    @allure.step('Нажать кнопку оформления заказа')
    def click_order_button(self):
        self.click(MainPageLocators.order_button)

    @allure.step('Закрыть модальное окно заказа')
    def close_order_modal(self):
        if self.is_visible(MainPageLocators.close_order_modal, timeout=2):
            self.click(MainPageLocators.close_order_modal)
        elif self.is_visible(MainPageLocators.modal_overlay, timeout=2):
            self.click(MainPageLocators.modal_overlay)

    @allure.step('Получить финальный номер заказа из модального окна')
    def get_final_order_number(self, timeout=15):
        # ждём исчезновения прелоадера (временного номера 9999)
        try:
            self.wait_not_visible(MainPageLocators.order_number_loading, timeout=timeout)
        except:
            # если прелоадера нет — продолжаем
            pass

        if self.is_visible(MainPageLocators.order_number_final, timeout=5):
            return self.get_text(MainPageLocators.order_number_final)
        return None

    @allure.step('Создать заказ через UI и вернуть финальный номер')
    def create_order_ui(self):
        self.drag_ingredient_to_constructor()
        self.click_order_button()
        order_number = self.get_final_order_number()
        self.close_order_modal()
        return order_number

    @allure.step('Получить текущий URL страницы')
    def get_current_url(self):
        return self.driver.current_url
    