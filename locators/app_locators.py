"""MarketFreshAndroid activity_main.xml과 strings.xml에 정의된 네이티브 요소."""

from appium.webdriver.common.appiumby import AppiumBy


class AppLocators:
    """Accessibility ID를 우선 사용하고 없는 요소는 resource-id로 찾는다."""

    refresh = (AppiumBy.ACCESSIBILITY_ID, "새로고침")
    settings = (AppiumBy.ACCESSIBILITY_ID, "서버 연결 설정")
    server_address = (AppiumBy.ACCESSIBILITY_ID, "서버 주소")
    connect = (AppiumBy.ID, "android:id/button1")
    cancel = (AppiumBy.ID, "android:id/button2")

    def __init__(self, package: str):
        """실행 패키지에 맞춰 네이티브 리소스 ID를 만든다."""
        self.title = (AppiumBy.ID, f"{package}:id/page_title")
        self.home = (AppiumBy.ID, f"{package}:id/nav_home")
        self.cart = (AppiumBy.ID, f"{package}:id/nav_cart")
        self.account = (AppiumBy.ID, f"{package}:id/nav_account")
        self.webview = (AppiumBy.ID, f"{package}:id/webview")
        self.error_message = (AppiumBy.ID, f"{package}:id/error_message")
