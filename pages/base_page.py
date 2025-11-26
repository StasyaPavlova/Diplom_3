from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
import allure

class BasePage:

    def __init__(self, driver, timeout=10):
        self.driver = driver
        self._timeout = timeout

    
    @allure.step('Ждать видимости элемента')
    def wait_visible(self, locator, timeout=None):
        t = timeout or self._timeout
        return WebDriverWait(self.driver, t).until(EC.visibility_of_element_located(locator))

    @allure.step('Ждать присутствия элемента в DOM')
    def wait_present(self, locator, timeout=None):
        t = timeout or self._timeout
        return WebDriverWait(self.driver, t).until(EC.presence_of_element_located(locator))

    @allure.step('Ждать кликабельности элемента')
    def wait_clickable(self, locator, timeout=None):
        t = timeout or self._timeout
        return WebDriverWait(self.driver, t).until(EC.element_to_be_clickable(locator))

    @allure.step('Ждать, пока элемент исчезнет')
    def wait_not_visible(self, locator, timeout=None):
        t = timeout or self._timeout
        return WebDriverWait(self.driver, t).until(EC.invisibility_of_element_located(locator))

    
    @allure.step('Клик по элементу')
    def click(self, locator):
        el = self.wait_clickable(locator)
        try:
            el.click()
        except Exception:
            # fallback via JS
            el = self.wait_visible(locator)
            self.driver.execute_script("arguments[0].click();", el)
        return el

    @allure.step('Ввести текст')
    def send_keys(self, locator, text):
        el = self.wait_visible(locator)
        el.clear()
        el.send_keys(text)
        return el

    @allure.step('Получить текст элемента')
    def get_text(self, locator):
        el = self.wait_visible(locator)
        return el.text.strip()

    @allure.step('Найти несколько элементов (без ожидания видимости всех)')
    def find_elements(self, locator):
        return self.driver.find_elements(*locator)

    
    @allure.step('Проверить видимость элемента')
    def is_visible(self, locator, timeout=3):
        try:
            self.wait_visible(locator, timeout)
            return True
        except:
            return False

    @allure.step('Проверить, что элемент исчез')
    def is_not_visible(self, locator, timeout=3):
        try:
            self.wait_not_visible(locator, timeout)
            return True
        except:
            return False

    
    @allure.step('Перетащить элемент (drag and drop)')
    def drag_and_drop(self, source_locator, target_locator):
        source = self.wait_visible(source_locator)
        target = self.wait_visible(target_locator)
        try:
            ActionChains(self.driver).drag_and_drop(source, target).perform()
        except Exception:
            # JS fallback (HTML5)
            script = """
            function createEvent(type) {
                var event = new CustomEvent(type, {bubbles: true, cancelable: true});
                event.dataTransfer = {
                    data: {},
                    setData: function(type, val) { this.data[type] = val; },
                    getData: function(type) { return this.data[type]; }
                };
                return event;
            }
            var src = arguments[0];
            var dst = arguments[1];
            var dragStart = createEvent('dragstart');
            src.dispatchEvent(dragStart);
            var drop = createEvent('drop');
            dst.dispatchEvent(drop);
            var dragEnd = createEvent('dragend');
            src.dispatchEvent(dragEnd);
            """
            self.driver.execute_script(script, source, target)

    
    @allure.step('Ждать загрузки страницы (document.readyState == complete)')
    def wait_for_page_load(self, timeout=None):
        t = timeout or self._timeout
        WebDriverWait(self.driver, t).until(
            lambda d: d.execute_script('return document.readyState') == 'complete'
        )

    @allure.step('Принудительно закрыть модальные окна (ESC/клик по оверлею)')
    def force_close_modals(self):
        try:
            self.driver.execute_script("""
                document.dispatchEvent(new KeyboardEvent('keydown', {'key':'Escape'}));
                document.querySelectorAll('[class*=\"overlay\"],[class*=\"Modal\"],[class*=\"modal\"]').forEach(function(n){ try{ n.click(); } catch(e){} });
            """)
        except:
            pass

   
    @allure.step('Закрыть все возможные модальные окна, если они есть')
    def close_all_modals_if_present(self):
        overlay_classnames = ['overlay', 'Modal', 'modal']
        modals = [
            element for class_name in overlay_classnames
            for element in self.find_elements((By.CSS_SELECTOR, f'[class*="{class_name}"]'))
        ]
        for modal in modals:
            try:
                modal.click()
            except:
                pass
            