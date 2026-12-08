"""Helpers riêng cho bài A2 tuần 9."""
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


def visible(driver, locator, timeout=20):
    return WebDriverWait(driver, timeout).until(EC.visibility_of_element_located(locator))


def login_as(driver, username, password="secret_sauce"):
    for locator, value in (
        ((AppiumBy.ACCESSIBILITY_ID, "test-Username"), username),
        ((AppiumBy.ACCESSIBILITY_ID, "test-Password"), password),
    ):
        field = visible(driver, locator)
        field.clear()
        field.send_keys(value)
    if driver.is_keyboard_shown():
        driver.hide_keyboard()
    WebDriverWait(driver, 20).until(
        EC.element_to_be_clickable((AppiumBy.ACCESSIBILITY_ID, "test-LOGIN"))
    ).click()
    return visible(driver, (AppiumBy.ACCESSIBILITY_ID, "test-PRODUCTS"))
