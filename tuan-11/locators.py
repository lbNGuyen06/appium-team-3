"""Locator tập trung cho các Page Object của nhóm A2."""
from appium.webdriver.common.appiumby import AppiumBy


class L:
    USERNAME = (AppiumBy.ACCESSIBILITY_ID, "test-Username")
    PASSWORD = (AppiumBy.ACCESSIBILITY_ID, "test-Password")
    LOGIN = (AppiumBy.ACCESSIBILITY_ID, "test-LOGIN")
    PRODUCTS = (AppiumBy.ACCESSIBILITY_ID, "test-PRODUCTS")
    ITEM = (AppiumBy.ACCESSIBILITY_ID, "test-Item")
    ITEM_TITLE = (AppiumBy.ACCESSIBILITY_ID, "test-Item title")
    ADD = (AppiumBy.ACCESSIBILITY_ID, "test-ADD TO CART")
    REMOVE = (AppiumBy.ACCESSIBILITY_ID, "test-REMOVE")
    CART = (AppiumBy.ACCESSIBILITY_ID, "test-Cart")
    CART_CONTENT = (AppiumBy.ACCESSIBILITY_ID, "test-Cart Content")
    # Trong giỏ hàng không có "test-Item title"; tên nằm ở TextView đầu của "test-Description".
    CART_ITEM_NAME = (
        AppiumBy.XPATH,
        './/*[@content-desc="test-Description"]/android.widget.TextView[1]',
    )
    CONTINUE_SHOPPING = (AppiumBy.ACCESSIBILITY_ID, "test-CONTINUE SHOPPING")
    MENU = (AppiumBy.ACCESSIBILITY_ID, "test-Menu")
    RESET = (AppiumBy.ACCESSIBILITY_ID, "test-RESET APP STATE")
    LOGOUT = (AppiumBy.ACCESSIBILITY_ID, "test-LOGOUT")
