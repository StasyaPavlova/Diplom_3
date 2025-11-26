from pages.base_page import BasePage
from locators.locators import AuthPageLocators, MainPageLocators
from data.urls import MainUrl, URLS
import allure

class LoginPage(BasePage):

    def __init__(self, driver):
        super().__init__(driver)
        self.url = MainUrl.MAIN_URL + URLS.url_login

    @allure.step('Открыть страницу авторизации')
    def open(self):
        self.driver.get(self.url)
        self.wait_for_page_load()

    @allure.step('Ввести email')
    def set_email(self, email):
        self.send_keys(AuthPageLocators.email_input, email)

    @allure.step('Ввести пароль')
    def set_password(self, password):
        self.send_keys(AuthPageLocators.password_input, password)

    @allure.step('Кликнуть на кнопку "Войти"')
    def click_login_button(self):
        
        self.close_all_modals_if_present()
        self.click(AuthPageLocators.login_account_btn)

    @allure.step('Выполнить авторизацию пользователя')
    def login(self, email, password):
        self.set_email(email)
        self.set_password(password)
        self.click_login_button()
        self.wait_for_page_load()

    @allure.step('Проверить видимость формы авторизации')
    def is_auth_form_visible(self):
        return self.is_visible(AuthPageLocators.auth_form, timeout=5)
    