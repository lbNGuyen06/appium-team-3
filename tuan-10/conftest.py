"""Appium fixtures cho bài A3 tuần 10."""
import os
from pathlib import Path

import pytest
from appium import webdriver
from appium.options.android import UiAutomator2Options
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from appium.webdriver.common.appiumby import AppiumBy

ROOT = Path(__file__).parent


@pytest.fixture
def driver():
    options = UiAutomator2Options().load_capabilities({
        "platformName": "Android", "appium:automationName": "UiAutomator2",
        "appium:deviceName": "Android Emulator", "appium:udid": os.environ["ANDROID_UDID"],
        "appium:appPackage": "com.swaglabsmobileapp",
        "appium:appActivity": "com.swaglabsmobileapp.MainActivity",
        "appium:noReset": False, "appium:adbExecTimeout": 60000,
    })
    session = webdriver.Remote(os.getenv("APPIUM_URL", "http://127.0.0.1:4723"), options=options)
    session.implicitly_wait(0)
    try:
        session.update_settings({"waitForIdleTimeout": 1000})
        yield session
    finally:
        session.quit()


@pytest.fixture
def logged_in(driver):
    for name, value in (("test-Username", "standard_user"), ("test-Password", "secret_sauce")):
        field = WebDriverWait(driver, 20).until(EC.visibility_of_element_located((AppiumBy.ACCESSIBILITY_ID, name)))
        field.clear()
        field.send_keys(value)
    if driver.is_keyboard_shown():
        driver.hide_keyboard()
    WebDriverWait(driver, 20).until(EC.element_to_be_clickable((AppiumBy.ACCESSIBILITY_ID, "test-LOGIN"))).click()
    WebDriverWait(driver, 20).until(EC.visibility_of_element_located((AppiumBy.ACCESSIBILITY_ID, "test-PRODUCTS")))
    return driver


@pytest.fixture
def evidence(request, driver):
    def save(suffix="result"):
        folder = ROOT / "anh"
        folder.mkdir(exist_ok=True)
        path = folder / f"{request.node.name}-{suffix}.png"
        assert driver.save_screenshot(str(path)) and path.stat().st_size > 0
        return path
    return save


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    session = item.funcargs.get("driver") if report.failed else None
    if session:
        folder = ROOT / "debug"
        folder.mkdir(exist_ok=True)
        try:
            session.save_screenshot(str(folder / f"{item.name}.png"))
            (folder / f"{item.name}.xml").write_text(session.page_source, encoding="utf-8")
        except Exception as exc:
            report.sections.append(("Không lưu được debug", str(exc)))
