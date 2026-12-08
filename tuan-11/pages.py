"""Page Object cho các luồng A2 từ tuần 6 đến tuần 10."""
from appium.webdriver.common.appiumby import AppiumBy
from appium.webdriver.extensions.android.nativekey import AndroidKey
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from locators import L

APP_PACKAGE = "com.swaglabsmobileapp"


class BasePage:
    def __init__(self, driver, timeout=20):
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout)

    def visible(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator))

    def click(self, locator):
        self.wait.until(EC.element_to_be_clickable(locator)).click()


class LoginPage(BasePage):
    def login(self, username="standard_user", password="secret_sauce"):
        for locator, value in ((L.USERNAME, username), (L.PASSWORD, password)):
            field = self.visible(locator)
            field.clear()
            field.send_keys(value)
        if self.driver.is_keyboard_shown():
            self.driver.hide_keyboard()
        self.click(L.LOGIN)
        self.visible(L.PRODUCTS)
        return ProductsPage(self.driver)


class ProductsPage(BasePage):
    def product(self, name):
        locator = (
            AppiumBy.XPATH,
            f'//*[@content-desc="test-Item"][.//*[@text="{name}"]]',
        )
        return self.wait.until(EC.presence_of_element_located(locator))

    def items(self):
        return self.driver.find_elements(*L.ITEM)

    def add_to_cart(self, name):
        self.product(name).find_element(*L.ADD).click()
        return self

    def open_cart(self):
        self.click(L.CART)
        return CartPage(self.driver)

    def open_menu(self):
        self.click(L.MENU)
        return MenuPage(self.driver)


class CartPage(BasePage):
    def item_names(self):
        result = []
        for item in self.driver.find_elements(*L.ITEM):
            titles = item.find_elements(*L.ITEM_TITLE)
            if titles:
                result.append(titles[0].text)
        return result

    def remove(self, name):
        def find_item_names(_):
            names = self.item_names()
            return names if name in names else False

        current_names = self.wait.until(find_item_names)
        remaining_names = [item_name for item_name in current_names if item_name != name]
        row_locator = (
            AppiumBy.XPATH,
            f'//*[@content-desc="test-Item"][.//*[@text="{name}"]]'
        )
        # Cùng thao tác đã dùng trong tuần 6: lấy đúng hàng rồi click nút REMOVE.
        row = self.driver.find_element(*row_locator)
        row.find_element(*L.REMOVE).click()

        def cart_count(driver):
            cart = driver.find_element(*L.CART)
            digits = [
                element.text for element in cart.find_elements(
                    AppiumBy.CLASS_NAME, "android.widget.TextView"
                ) if element.text.isdigit()
            ]
            return int(digits[0]) if digits else 0

        WebDriverWait(self.driver, 10).until(
            lambda driver: cart_count(driver) == len(remaining_names)
        )
        # Chờ RecyclerView cập nhật xong; ngay sau click danh sách có thể tạm thời rỗng.
        self.wait.until(lambda _: set(self.item_names()) == set(remaining_names))
        return self

    def continue_shopping(self):
        self.click(L.CONTINUE_SHOPPING)
        return ProductsPage(self.driver)


class MenuPage(BasePage):
    def reset_app_state(self):
        self.click(L.RESET)
        self.wait.until(EC.invisibility_of_element_located(L.RESET))
        return ProductsPage(self.driver)

    def logout(self):
        self.click(L.LOGOUT)
        self.visible(L.USERNAME)
        return LoginPage(self.driver)


class AppSession:
    """Thao tác vòng đời ứng dụng và thanh thông báo Android."""
    def __init__(self, driver, timeout=20):
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout)

    def background_and_reactivate(self, seconds=2):
        activity = self.driver.current_activity
        self.driver.background_app(seconds)
        self.driver.activate_app(APP_PACKAGE)
        self.wait.until(lambda d: d.query_app_state(APP_PACKAGE) == 4)
        self.wait.until(EC.visibility_of_element_located(L.PRODUCTS))
        assert self.driver.current_activity == activity
        return ProductsPage(self.driver)

    def open_and_close_notifications(self):
        activity = self.driver.current_activity
        self.driver.open_notifications()
        self.driver.press_keycode(AndroidKey.BACK)

        def app_screen(driver):
            if driver.find_elements(*L.PRODUCTS):
                return "products"
            if driver.find_elements(*L.USERNAME):
                return "login"
            return False

        try:
            screen = WebDriverWait(self.driver, 8).until(app_screen)
        except TimeoutException:
            size = self.driver.get_window_size()
            width, height = size["width"], size["height"]
            for attempt in range(2):
                self.driver.execute_script("mobile: swipeGesture", {
                    "left": int(width * 0.40), "top": int(height * 0.10),
                    "width": int(width * 0.20), "height": int(height * 0.80),
                    "direction": "up", "percent": 0.70,
                })
                try:
                    screen = WebDriverWait(self.driver, 8).until(app_screen)
                    break
                except TimeoutException:
                    if attempt == 1:
                        raise AssertionError(
                            "Đã gửi BACK và vuốt đóng notification shade nhưng app không quay lại"
                        )
        assert self.driver.query_app_state(APP_PACKAGE) == 4
        assert self.driver.current_activity == activity
        return screen
