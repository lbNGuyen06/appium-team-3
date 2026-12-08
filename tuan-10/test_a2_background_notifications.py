"""A2 tuần 10: chạy nền, mở lại ứng dụng và thanh thông báo Android."""
from appium.webdriver.common.appiumby import AppiumBy
from appium.webdriver.extensions.android.nativekey import AndroidKey
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

APP_PACKAGE = "com.swaglabsmobileapp"
RUNNING_IN_FOREGROUND = 4


def test_a2_background_and_reactivate(logged_in, evidence):
    driver = logged_in
    activity_before = driver.current_activity
    # background_app(seconds) chờ app ở nền rồi tự tiếp tục sau khoảng thời gian đó.
    driver.background_app(2)
    driver.activate_app(APP_PACKAGE)
    WebDriverWait(driver, 20).until(
        lambda d: d.query_app_state(APP_PACKAGE) == RUNNING_IN_FOREGROUND
    )
    assert driver.query_app_state(APP_PACKAGE) == RUNNING_IN_FOREGROUND
    WebDriverWait(driver, 20).until(
        EC.visibility_of_element_located((AppiumBy.ACCESSIBILITY_ID, "test-PRODUCTS"))
    )
    assert driver.current_activity == activity_before
    evidence("reactivated")


def test_a2_open_notification_shade_and_return(logged_in, evidence):
    driver = logged_in
    activity_before = driver.current_activity
    driver.open_notifications()
    driver.press_keycode(AndroidKey.BACK)

    def app_screen(d):
        if d.find_elements(AppiumBy.ACCESSIBILITY_ID, "test-PRODUCTS"):
            return "products"
        if d.find_elements(AppiumBy.ACCESSIBILITY_ID, "test-Username"):
            return "login"
        return False

    try:
        screen = WebDriverWait(driver, 8).until(app_screen)
    except TimeoutException:
        # Emulator điều hướng bằng gesture đôi khi không nhận BACK khi shade mở; vuốt bảng lên để đóng.
        size = driver.get_window_size()
        width, height = size["width"], size["height"]
        for _ in range(2):
            driver.execute_script("mobile: swipeGesture", {
                "left": int(width * 0.40),
                "top": int(height * 0.10),
                "width": int(width * 0.20),
                "height": int(height * 0.80),
                "direction": "up",
                "percent": 0.70,
            })
            try:
                screen = WebDriverWait(driver, 8).until(app_screen)
                break
            except TimeoutException:
                if _ == 1:
                    raise AssertionError(
                        "Đã gửi BACK và vuốt đóng notification shade nhưng app vẫn không hiện màn đăng nhập hoặc PRODUCTS"
                    )
    assert driver.query_app_state(APP_PACKAGE) == RUNNING_IN_FOREGROUND
    assert driver.current_activity == activity_before
    # App demo có thể khởi động lại ở màn đăng nhập vì không lưu trạng thái phiên.
    evidence(f"notification-return-{screen}")
