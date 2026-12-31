"""홈 UI 동작과 API 데이터를 연결하는 시나리오."""
from locators.base_locators import BaseLocators
from locators.common_locators import CommonLocators
from pages.base_page import BasePage
from pages.commons.common_action import CommonAction
from pages.home.home_data import HomeData
from pages.home.home_page import HomePage
from utilities.logger import get_logger


class HomeAction(BasePage):
    """기본 홈 여정과 API 기준 상품 검색 검증을 제공한다."""
    logger = get_logger(__name__)

    def __init__(self, driver, settings, api_session):
        """Page·Data·공통 Action 객체를 생성한다."""
        try:
            super().__init__(driver, settings)
            self.common_locator = CommonLocators()
            # self.common_data = Commondata(self.driver, base_url)
            self.home_page = HomePage(self.driver, self. settings)
            self.home_data = HomeData(api_session, self.settings)
            self.common_action = CommonAction(self.driver, self.settings)

        except Exception:
            self.logger.exception("HomeAction.__init__ 실패")
            raise


    def section_product_click(self, key: str) -> dict:
        """API로 선택한 상품을 구좌에서 찾아 상세로 이동한다."""
        max_attempts = 3  # 최초 실행을 포함한 최대 시도 횟수
        attempt = 0
        while attempt < max_attempts:
            attempt += 1
            target_product_id = 0
            page_number = 0
            try:
                self.switch_to_webview()

                if attempt > 1:
                    # 중간에 넘긴 구좌를 첫 묶음부터 다시 확인한다.
                    self.common_action.logo_click()

                self.wait_hidden(self.common_locator.loading)

                selected_product = self.home_data.get_random_section_product(key)
                assert isinstance(selected_product, dict), f"상품 정보는 딕셔너리여야 합니다: 구좌={key}"
                assert "id" in selected_product, f"상품 ID가 누락되었습니다: 구좌={key}"

                target_product_id = selected_product.get("id", 0)
                target_product_name = selected_product.get("name", "")

                cards = self.home_page.section_product_cards(key)
                # assert self.wait_visible(cards, timeout=5000, index=0), \
                #     f"상품 카드가 표시되지 않았습니다: 구좌={key}"

                total_pages = self.home_data.section_len(key)

                self.scroll_to_element(cards)

                for page_index in range(total_pages):
                    page_number = page_index + 1

                    # 상품 카드가 표시되어 있는지 먼저 확인한다.
                    assert self.is_displayed(cards, timeout=3500), \
                        f"상품 카드가 표시되지 않았습니다: 구좌={key}, 묶음={page_number}"


                    if self.home_page.section_product_display(target_product_id, key):
                        self.common_action.product_select(
                                target_product_id, section_key=key
                            )
                        break

                    # 마지막 묶음에서는 다음 버튼을 누르지 않는다.
                    if page_index < total_pages - 1:
                        self.home_page.section_next_click(key)



                else:
                    raise AssertionError(
                        f"구좌에서 상품을 찾지 못했습니다: "
                        f"구좌={key}, 상품코드={target_product_id}"
                    )

                return {
                    "target_product_code": target_product_id,
                    "target_product_name": target_product_name
                }

            except Exception:
                self.logger.exception(
                    "Homeaction.section_product_click 실패: 시도=%s/%s, 구좌=%r, 상품코드=%s, 묶음=%s",
                    attempt, max_attempts, key, target_product_id, page_number,
                )
                if attempt == max_attempts:
                    raise

    def verify_section_product_info(self, key: str) -> dict[str, bool]:
        """구좌에서 임의의 상품 하나를 찾아 필드별 검증 결과를 반환한다."""
        attempt = 0
        max_attempts = 3
        # page_size = 5  # 웹 화면의 구좌별 한 묶음 크기

        while attempt < max_attempts:
            attempt += 1
            page_number = 0

            try:
                self.switch_to_webview()

                if attempt > 1:
                    # 최초 실행과 재시도 모두 첫 묶음에서 시작한다.
                    self.common_action.logo_click()

                self.wait_hidden(self.common_locator.loading)

                # 상품 정보 조회와 선택은 재시도 밖에서 한 번만 수행한다.
                selected_product = self.home_data.get_random_section_product(key)
                assert isinstance(selected_product, dict), f"상품 정보는 딕셔너리여야 합니다: 구좌={key}"
                assert "id" in selected_product, f"상품 ID가 누락되었습니다: 구좌={key}"

                target_product_id = selected_product.get("id", 0)
                target_product_name = selected_product.get("name", "")

                cards = self.home_page.section_product_cards(key)
                total_pages = self.home_data.section_len(key)

                self.scroll_to_element(cards)

                for page_index in range(total_pages):
                    page_number = page_index + 1
                    # 상품 카드가 표시되어 있는지 먼저 확인한다.

                    assert self.is_displayed(cards, timeout=5000), \
                        f"상품 카드가 표시되지 않았습니다: 구좌={key}, 묶음={page_number}"

                    if self.home_page.section_product_display(target_product_id, key):
                        field_value_results = (
                            self.common_action.product_card_values(
                                selected_product,
                                section_key=key,
                            )
                        )

                        self.logger.info(
                            "구좌 상품 정보 검증 결과: "
                            "구좌=%s, 상품코드=%s, 묶음=%s, 결과=%s",
                            key,
                            target_product_id,
                            page_number,
                            field_value_results,
                        )

                        return field_value_results

                    # 마지막 묶음에서는 다음 버튼을 누르지 않는다.
                    if page_index < total_pages - 1:
                        self.home_page.section_next_click(key)

                raise AssertionError(
                    f"구좌에서 상품을 찾지 못했습니다: "
                    f"구좌={key}, 상품코드={target_product_id}"
                )

            except Exception:
                self.logger.exception(
                    "구좌 상품 정보 검증 중 오류: "
                    "시도=%s/%s, 구좌=%s, 상품코드=%s, 묶음=%s",
                    attempt,
                    max_attempts,
                    key,
                    target_product_id,
                    page_number,
                )

                if attempt == max_attempts:
                    raise
