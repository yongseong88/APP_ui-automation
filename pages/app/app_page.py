"""Android 네이티브 버튼과 서버 설정의 사용자 동작."""

from locators.app_locators import AppLocators
from pages.base_page import BasePage


class AppPage(BasePage):
    """앱 상·하단 네이티브 UI를 조작한다."""

    def __init__(self, driver, settings):
        """실행 패키지에 맞는 로케이터 객체를 생성한다."""
        super().__init__(driver, settings)
        self.locators = AppLocators(settings.capabilities.get("appium:appPackage", ""))

    def shell_is_displayed(self) -> bool:
        """앱 제목과 주요 네이티브 탐색 버튼의 노출을 확인한다."""
        self.switch_to_native()
        return all(self.is_displayed(locator) for locator in (
            self.locators.title, self.locators.home, self.locators.cart,
            self.locators.account, self.locators.settings,
        ))

    def open_settings(self) -> None:
        """서버 연결 설정 버튼을 눌러 주소 입력창을 연다."""
        self.switch_to_native()
        self.element_by_click(self.locators.settings)
        self.wait_visible(self.locators.server_address)

    def settings_is_displayed(self) -> bool:
        """서버 주소 입력란이 표시되는지 확인한다."""
        self.switch_to_native()
        return self.is_displayed(self.locators.server_address)

    def cancel_settings(self) -> None:
        """설정 변경 없이 취소 버튼을 누르고 창이 닫힐 때까지 기다린다."""
        self.switch_to_native()
        self.element_by_click(self.locators.cancel)
        self.wait_hidden(self.locators.server_address)

    def connect_server(self, address: str) -> None:
        """앱 설정 UI로 기기에서 접근 가능한 백엔드 주소를 지정한다."""
        self.open_settings()
        self.input_text(self.locators.server_address, address)
        self.hide_keyboard()
        self.element_by_click(self.locators.connect)
        self.wait_hidden(self.locators.server_address)

    def open_home(self) -> None:
        """네이티브 홈 버튼을 눌러 홈 화면으로 이동한다."""
        self.switch_to_native()
        self.element_by_click(self.locators.home)
