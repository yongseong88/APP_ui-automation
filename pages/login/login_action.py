"""홈 진입부터 로그인 결과까지 연결하는 앱 사용자 여정."""

from pages.commons.common_action import CommonAction
from pages.home.home_page import HomePage
from pages.login.login_data import LoginData
from pages.login.login_page import LoginPage


class LoginAction:
    """페이지 조작·테스트 데이터·결과 검증을 조합한다."""

    def __init__(self, driver, settings):
        """시나리오에 필요한 객체를 생성해 재사용한다."""
        self.common_action = CommonAction(driver, settings)
        self.home_page = HomePage(driver, settings)
        self.login_page = LoginPage(driver, settings)
        self.login_data = LoginData()

    def login(self, username: str, password: str) -> None:
        """홈의 로그인 링크로 이동해 계정을 입력하고 제출한다."""
        self.common_action.start_as_guest()
        self.home_page.go_to_login()
        self.login_page.wait_loaded()
        self.login_page.set_id(username)
        self.login_page.set_pwd(password)
        self.login_page.login_submit()

    def verify_success(self) -> None:
        """정상 계정으로 로그인하면 홈과 사용자명이 표시되는지 검증한다."""
        account = self.login_data.account()
        self.login(account.get("username", ""), account.get("password", ""))
        self.home_page.wait_loaded()
        assert self.home_page.is_loaded(), "로그인 후 홈 화면으로 이동하지 않았습니다."
        assert self.home_page.user_is_displayed(account.get("username", "")), "로그인 사용자명 불일치"

    def verify_failure(self) -> None:
        """잘못된 비밀번호 입력 시 로그인 화면과 오류 문구를 검증한다."""
        account = self.login_data.account()
        messages = self.login_data.messages()
        self.login(account.get("username", ""), account.get("invalid_password", ""))
        assert self.login_page.error_is_displayed(messages.get("invalid_message", "")), "로그인 실패 문구 불일치"

    def verify_logout(self) -> None:
        """로그인 후 로그아웃하면 비회원 홈 상태로 돌아오는지 검증한다."""
        self.verify_success()
        self.home_page.logout()
        self.home_page.wait_loaded()
        messages = self.login_data.messages()
        assert self.home_page.is_loaded(), "로그아웃 후 홈 이동 실패"
        assert self.home_page.guest_is_displayed(messages.get("guest", "")), "로그아웃 후 로그인 링크 미노출"
