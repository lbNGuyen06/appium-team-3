"""Appium fixtures cho bài A2 tuần 9."""
import os
from pathlib import Path

import pytest
from appium import webdriver
from appium.options.android import UiAutomator2Options

from helpers import login_as

ROOT = Path(__file__).parent


@pytest.fixture
def driver():
    options = UiAutomator2Options().load_capabilities({
        "platformName": "Android",
        "appium:automationName": "UiAutomator2",
        "appium:deviceName": "Android Emulator",
        "appium:udid": os.environ["ANDROID_UDID"],
        "appium:appPackage": "com.swaglabsmobileapp",
        "appium:appActivity": "com.swaglabsmobileapp.MainActivity",
        "appium:noReset": False,
        "appium:adbExecTimeout": 60000,
        "appium:autoGrantPermissions": True,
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
    login_as(driver, "standard_user")
    return driver


@pytest.fixture
def evidence(request, driver):
    def save(suffix="result", element=None):
        folder = ROOT / "anh"
        folder.mkdir(exist_ok=True)
        path = folder / f"{request.node.name}-{suffix}.png"
        ok = element.screenshot(str(path)) if element else driver.save_screenshot(str(path))
        assert ok and path.stat().st_size > 0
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

