"""A2 tuần 9: đăng nhập nhanh và kiểm tra tài khoản problem_user."""
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from helpers import login_as


def test_a2_problem_user_login_and_catalog(driver, evidence):
    login_as(driver, "problem_user")
    products = WebDriverWait(driver, 20).until(
        EC.visibility_of_element_located((AppiumBy.ACCESSIBILITY_ID, "test-PRODUCTS"))
    )
    assert products.is_displayed()
    items = WebDriverWait(driver, 20).until(
        lambda d: d.find_elements(AppiumBy.ACCESSIBILITY_ID, "test-Item")
    )
    assert items
    evidence("first-product", element=items[0])

    # RecyclerView chỉ đưa một phần danh mục vào accessibility tree cùng lúc.
    names = set()
    container = products
    expected = {
        "Sauce Labs Backpack", "Sauce Labs Bike Light", "Sauce Labs Bolt T-Shirt",
        "Sauce Labs Fleece Jacket", "Sauce Labs Onesie",
        "Test.allTheThings() T-Shirt (Red)",
    }
    for _ in range(10):
        names.update(
            title.text for title in driver.find_elements(
                AppiumBy.ACCESSIBILITY_ID, "test-Item title"
            ) if title.text
        )
        if not driver.execute_script("mobile: scrollGesture", {
            "elementId": container.id, "direction": "down", "percent": 0.55,
        }):
            break
        container = WebDriverWait(driver, 20).until(
            EC.visibility_of_element_located((AppiumBy.ACCESSIBILITY_ID, "test-PRODUCTS"))
        )
    assert names == expected, f"Thiếu/sai sản phẩm: {names}"
    evidence()


def test_a2_problem_user_product_details(driver, evidence):
    login_as(driver, "problem_user")
    item = WebDriverWait(driver, 20).until(
        lambda d: d.find_element(
            AppiumBy.XPATH,
            '//*[@content-desc="test-Item"][.//*[@text="Sauce Labs Backpack"]]',
        )
    )
    title = item.find_element(AppiumBy.ACCESSIBILITY_ID, "test-Item title")
    assert title.text == "Sauce Labs Backpack"
    before = title.get_attribute("text")
    title.click()
    detail = WebDriverWait(driver, 15).until(
        EC.visibility_of_element_located((AppiumBy.ACCESSIBILITY_ID, "test-Price"))
    )
    assert detail.text.startswith("$")
    assert before == "Sauce Labs Backpack"
    evidence()


def test_a2_problem_user_scroll_catalog(driver, evidence):
    login_as(driver, "problem_user")
    container = WebDriverWait(driver, 20).until(
        EC.visibility_of_element_located((AppiumBy.ACCESSIBILITY_ID, "test-PRODUCTS"))
    )
    for _ in range(5):
        found = driver.find_elements(
            AppiumBy.XPATH,
            '//*[@content-desc="test-Item"][.//*[@text="Sauce Labs Fleece Jacket"]]',
        )
        if found:
            break
        can_scroll = driver.execute_script("mobile: scrollGesture", {
            "elementId": container.id, "direction": "down", "percent": 0.55,
        })
        if not can_scroll:
            break
    assert found, "Không tìm thấy Fleece Jacket sau khi cuộn danh mục"
    title = found[0].find_element(AppiumBy.ACCESSIBILITY_ID, "test-Item title")
    assert title.text == "Sauce Labs Fleece Jacket"
    evidence("scrolled-product", element=found[0])
