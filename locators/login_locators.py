"""로그인 WebView의 data-testid 선택자."""

from appium.webdriver.common.appiumby import AppiumBy


class LoginLocators:
    """로그인 화면 요소를 페이지 동작과 분리한다."""

    card = (AppiumBy.CSS_SELECTOR, '[data-testid="login-card"]')
    username = (AppiumBy.CSS_SELECTOR, '[data-testid="login-username"]')
    password = (AppiumBy.CSS_SELECTOR, '[data-testid="login-password"]')
    submit = (AppiumBy.CSS_SELECTOR, '[data-testid="login-submit"]')
    error = (AppiumBy.CSS_SELECTOR, '[data-testid="login-error"]')
