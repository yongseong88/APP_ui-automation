"""로그인 WebView의 입력·클릭·표시 확인 동작."""

from locators.login_locators import LoginLocators
from pages.base_page import BasePage


class LoginPage(BasePage):
    """로그인 화면 조작을 BasePage 함수로 조합한다."""

    def __init__(self, driver, settings):
        """로그인 화면 로케이터 객체를 생성한다."""
        super().__init__(driver, settings)
        self.locators = LoginLocators()

    def wait_loaded(self) -> None:
        """로그인 폼이 나타날 때까지 기다린다."""
        self.switch_to_webview()
        self.wait_visible(self.locators.card)

    def set_id(self, username: str) -> None:
        """아이디 입력란에 사용자명을 입력한다."""
        self.input_text(self.locators.username, username)

    def set_pwd(self, password: str) -> None:
        """비밀번호 입력란에 값을 입력한다."""
        self.input_text(self.locators.password, password)

    def login_submit(self) -> None:
        """키보드를 닫고 로그인 버튼을 누른다."""
        self.hide_keyboard()
        self.element_by_click(self.locators.submit)

    def error_is_displayed(self, expected: str) -> bool:
        """로그인 화면 유지 여부와 오류 문구를 확인한다."""
        return self.check_path("/login") and self.check_text(self.locators.error, expected)
