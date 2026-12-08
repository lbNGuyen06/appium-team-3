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

    def cart_count(self):
        """Số trên badge giỏ hàng; không có badge nghĩa là 0."""
        cart = self.driver.find_element(*L.CART)
        digits = [
            element.text for element in cart.find_elements(
                AppiumBy.CLASS_NAME, "android.widget.TextView"
            ) if element.text.isdigit()
        ]
        return int(digits[0]) if digits else 0

    def wait_cart_count(self, expected, timeout=10):
        WebDriverWait(self.driver, timeout).until(
            lambda _: self.cart_count() == expected,
            f"Badge giỏ hàng không về {expected}",
        )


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
        before = self.cart_count()
        self.product(name).find_element(*L.ADD).click()
        self.wait_cart_count(before + 1)
        return self

    def open_cart(self):
        self.click(L.CART)
        # Chờ màn giỏ hàng hiện ra trước khi đọc, tránh đọc nhầm danh sách rỗng.
        self.visible(L.CART_CONTENT)
        return CartPage(self.driver)

    def open_menu(self):
        self.click(L.MENU)
        return MenuPage(self.driver)


class CartPage(BasePage):
    def item_names(self):
        result = []
        for item in self.driver.find_elements(*L.ITEM):
            names = item.find_elements(*L.CART_ITEM_NAME)
            if names:
                result.append(names[0].text)
        return result

    def wait_item_names(self, expected):
        """Chờ danh sách trong giỏ đúng bằng expected (không tính thứ tự)."""
        self.wait.until(
            lambda _: set(self.item_names()) == set(expected),
            f"Giỏ hàng không có đúng {sorted(expected)}",
        )
        return self.item_names()

    def wait_empty(self):
        # Giỏ trống mới hiện nút CONTINUE SHOPPING ngay trên màn hình (giống tuần 6).
        self.visible(L.CONTINUE_SHOPPING)
        assert self.driver.find_elements(*L.ITEM) == []
        return self

    def remove(self, name):
        current_names = self.item_names()
        assert name in current_names, f"{name} không có trong giỏ: {current_names}"
        remaining_names = [item_name for item_name in current_names if item_name != name]
        row_locator = (
            AppiumBy.XPATH,
            f'//*[@content-desc="test-Item"][.//*[@text="{name}"]]'
        )
        # Cùng thao tác đã dùng trong tuần 6: lấy đúng hàng rồi click nút REMOVE.
        row = self.driver.find_element(*row_locator)
        row.find_element(*L.REMOVE).click()
        self.wait_cart_count(len(remaining_names))
        # Chờ danh sách cập nhật xong; ngay sau click danh sách có thể tạm thời rỗng.
        self.wait_item_names(remaining_names)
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
        """Mở rồi đóng thanh thông báo; app phải quay lại đúng màn Products, vẫn đăng nhập."""
        activity = self.driver.current_activity
        self.driver.open_notifications()
        # Chờ thanh thông báo che app rồi mới bấm BACK. Nếu BACK tới sớm, nó rơi vào app
        # và đưa người dùng về màn đăng nhập (lỗi của bản trước: ảnh "...-return-login").
        WebDriverWait(self.driver, 8).until(
            lambda d: not d.find_elements(*L.PRODUCTS),
            "Thanh thông báo không mở",
        )
        self.driver.press_keycode(AndroidKey.BACK)

        def back_on_products(driver):
            return bool(driver.find_elements(*L.PRODUCTS))

        try:
            WebDriverWait(self.driver, 8).until(back_on_products)
        except TimeoutException:
            # Một số bản Android không đóng shade bằng BACK: vuốt lên để đóng.
            size = self.driver.get_window_size()
            width, height = size["width"], size["height"]
            self.driver.execute_script("mobile: swipeGesture", {
                "left": int(width * 0.40), "top": int(height * 0.10),
                "width": int(width * 0.20), "height": int(height * 0.80),
                "direction": "up", "percent": 0.70,
            })
            WebDriverWait(self.driver, 8).until(
                back_on_products,
                "Đóng thanh thông báo xong nhưng app không quay lại màn Products",
            )
        assert not self.driver.find_elements(*L.USERNAME), "App bị đưa về màn đăng nhập"
        assert self.driver.query_app_state(APP_PACKAGE) == 4
        assert self.driver.current_activity == activity
        return ProductsPage(self.driver)
