"""Smoke suite Page Object cho nhóm A2, theo chức năng tuần 6–10."""
from locators import L
from pages import AppSession


BACKPACK = "Sauce Labs Backpack"
BIKE_LIGHT = "Sauce Labs Bike Light"


def test_a2_cart_add_remove(pages, evidence):
    products = pages.login().add_to_cart(BACKPACK).add_to_cart(BIKE_LIGHT)
    cart = products.open_cart()
    assert set(cart.item_names()) == {BACKPACK, BIKE_LIGHT}
    cart.remove(BACKPACK)
    assert cart.item_names() == [BIKE_LIGHT]
    evidence()


def test_a2_reset_app_state_clears_cart(pages, evidence):
    products = pages.login().add_to_cart(BACKPACK).add_to_cart(BIKE_LIGHT)
    menu = products.open_menu()
    products = menu.reset_app_state()
    cart = products.open_cart()
    assert cart.item_names() == []
    evidence("empty-cart")


def test_a2_logout_returns_to_login(pages, evidence):
    pages.login().open_menu().logout()
    assert pages.visible(L.USERNAME).is_displayed()
    assert pages.visible(L.PASSWORD).is_displayed()
    evidence()


def test_a2_problem_user_login_and_element_screenshot(pages, evidence):
    products = pages.login(username="problem_user")
    items = products.items()
    assert items, "problem_user không thấy sản phẩm"
    title = items[0].find_element(*L.ITEM_TITLE).text
    assert title
    evidence("first-product", element=items[0])


def test_a2_background_and_reactivate(pages, evidence):
    products = pages.login()
    AppSession(pages.driver).background_and_reactivate(seconds=2)
    assert products.visible(L.PRODUCTS).is_displayed()
    evidence("reactivated")


def test_a2_notification_shade_and_back(pages, evidence):
    pages.login()
    screen = AppSession(pages.driver).open_and_close_notifications()
    assert screen in {"products", "login"}
    evidence(f"notification-return-{screen}")
