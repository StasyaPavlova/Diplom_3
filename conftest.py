import pytest
import requests
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from data.user_data import Person
from data.urls import MainUrl, Endpoints, URLS

def pytest_addoption(parser):
    parser.addoption("--browser", default="chrome", help="Браузер: chrome или firefox")
    parser.addoption("--headless", action="store_true", help="Запуск в headless режиме")

@pytest.fixture
def driver(request):
    browser_name = request.config.getoption("--browser")
    headless = request.config.getoption("--headless")
    
    if browser_name == "chrome":
        options = ChromeOptions()
        if headless:
            options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        driver = webdriver.Chrome(options=options)
    elif browser_name == "firefox":
        options = FirefoxOptions()
        if headless:
            options.add_argument("--headless")
        driver = webdriver.Firefox(options=options)
    else:
        raise ValueError(f"Браузер {browser_name} не поддерживается")
    
    driver.set_window_size(1920, 1080)
    driver.implicitly_wait(5)
    
    yield driver
    driver.quit()

@pytest.fixture
def main_page(driver):
    from pages.main_page import MainPage
    page = MainPage(driver)
    page.open()
    return page

@pytest.fixture
def user_data():
    return Person.create_data_correct_user()

@pytest.fixture
def create_new_user(user_data):
    response = requests.post(MainUrl.MAIN_URL + Endpoints.CREATE_USER, json=user_data)
    yield user_data, response
    # teardown: попытка удаления пользователя
    try:
        if response.status_code == 200 and response.json():
            token = response.json().get("accessToken", "")
            # убрать префикс Bearer если есть
            if token.startswith("Bearer "):
                token = token.split(" ", 1)[1]
            headers = {'Authorization': f'Bearer {token}'}
            requests.delete(MainUrl.MAIN_URL + Endpoints.DELETE_USER, headers=headers)
    except Exception:
        pass

@pytest.fixture
def login_user(driver, create_new_user):
    user_data, response = create_new_user
    from pages.login_page import LoginPage
    login_page = LoginPage(driver)
    login_page.open()
    assert login_page.is_auth_form_visible(), "Форма авторизации не загрузилась"
    login_page.login(user_data["email"], user_data["password"])
    # Подтверждаем, что вернулись на главную
    from pages.main_page import MainPage
    MainPage(driver).wait_for_page_load(timeout=10)
    return user_data
