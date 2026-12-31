"""홈 WebView의 UI 동작만 정의한다."""

from selenium.webdriver.common.keys import Keys

from locators.common_locators import CommonLocators
from locators.home_locators import HomeLocators
from pages.base_page import BasePage
from utilities.logger import get_logger


class HomePage(BasePage):
    """데이터 조회는 Data 계층에 맡기고 사용자 동작을 제공한다."""
    logger = get_logger(__name__)

    def __init__(self, driver, settings):
        """홈 로케이터 객체를 한 번 생성해 재사용한다."""
        try:
            super().__init__(driver, settings)
            self.home_locator = HomeLocators()
            self.common_locator = CommonLocators()

        except Exception:
            self.logger.exception("HomePage.__init__ 실패")
            raise

    def section_product_cards(self, section_key: str):
        """현재 구좌 묶음의 상품 카드 요소 목록을 반환한다."""
        try:
            # self.switch_to_webview()
            return self.get_element_by_locator(self.home_locator.section_cards(section_key))

        except Exception:
            self.logger.exception(
                "HomePage.section_product_cards 실패: 구좌=%r", section_key,
            )
            raise

    def section_previous_click(self, section_key):
        """이전 버튼의 표시·활성 상태를 확인한 뒤 클릭한다."""
        try:
            if section_key is None:
                raise KeyError("구좌 키가 전달되지 않았습니다.")

            # self.wait_visible(self.common_locator.loading)
            # self.switch_to_webview()

            button = self.get_element_by_locator(
                self.home_locator.section_prev(section_key)
            )

            assert self.wait_visible(button, timeout=5000), \
                f"이전 버튼이 표시되지 않았습니다: 구좌={section_key}"

            assert button.is_enabled(), \
                f"이전 버튼이 비활성화되어 있습니다: 구좌={section_key}"

            self.element_by_click(button)

        except Exception:
            self.logger.exception(
                "HomePage.section_previous_click 실패: 구좌=%r", section_key,
            )
            raise

    def section_next_click(self, section_key):
        """다음 버튼의 표시·활성 상태를 확인한 뒤 클릭한다."""
        try:
            if section_key is None:
                raise KeyError("구좌 키가 전달되지 않았습니다.")

            # self.switch_to_webview()
            self.wait_hidden(self.common_locator.loading)
            button = self.get_element_by_locator(
                self.home_locator.section_next(section_key)
            )

            assert self.wait_visible(button, timeout=5000), \
                f"다음 버튼이 표시되지 않았습니다: 구좌={section_key}"
            assert button.is_enabled(), \
                f"다음 버튼이 비활성화되어 있습니다: 구좌={section_key}"

            self.element_by_click(button)

        except Exception:
            self.logger.exception(
                "HomePage.section_next_click 실패: 구좌=%r", section_key,
            )
            raise

    def section_product_display(self, product_id, section_key) -> bool:
        """상품의 실제 노출 여부를 확인한다."""

        product_locator = self.common_locator.product_card(
            product_id, section_key
        )

        grid_locator = self.home_locator.section_grid(section_key)

        return self.within_bounds(
            product_locator,
            grid_locator
        )








    # def wait_loaded(self) -> None:
    #     """앱 WebView로 전환하고 홈 상품과 인증 메뉴가 표시될 때까지 기다린다."""
    #     self.switch_to_webview()
    #     self.wait_visible(self.locators.section_cards)
    #     self.wait_visible(self.locators.auth_state)
    #
    #
    #
    #
    #
    # def is_loaded(self) -> bool:
    #     """홈 경로와 첫 번째 상품 카드 표시를 확인한다."""
    #     return self.check_path("/") and self.is_displayed(self.locators.section_cards)
    #
    # def go_to_login(self) -> None:
    #     """홈의 로그인 링크를 클릭해 로그인 화면으로 이동한다."""
    #     self.element_by_click(self.locators.login)
    #
    # def search(self, keyword: str) -> None:
    #     """검색창에 상품명을 입력하고 Enter로 검색한다."""
    #     self.input_text(self.locators.search, keyword)
    #     self.press_key(self.locators.search, Keys.ENTER)
    #     self.hide_keyboard()
    #     self.wait_visible(self.locators.search_title)
    #
    # def search_product_has_name(self, product_id: int, name: str) -> bool:
    #     """검색 결과의 지정 상품명이 기대값과 일치하는지 확인한다."""
    #     return self.check_text(self.locators.search_product_name(product_id), name)
    #
    # def user_is_displayed(self, username: str) -> bool:
    #     """로그인 후 사용자명이 표시되는지 확인한다."""
    #     return self.check_text(self.locators.auth_user, f"{username}님")
    #
    # def guest_is_displayed(self, text: str = "로그인") -> bool:
    #     """비로그인 상태에서 로그인 링크가 표시되는지 확인한다."""
    #     return self.check_text(self.locators.login, text)
    #
    # def logout(self) -> None:
    #     """헤더의 로그아웃 버튼을 클릭한다."""
    #     self.element_by_click(self.locators.logout)
    #
    # def logout_if_logged_in(self) -> None:
    #     """인증 메뉴 로딩 후 로그인 상태라면 UI에서 로그아웃한다."""
    #     self.wait_visible(self.locators.auth_state)
    #     if self.is_displayed(self.locators.logout, timeout=0):
    #         self.logout()
    #         self.wait_visible(self.locators.login)
