"""네이티브 앱 진입과 WebView 전환을 조합한다."""
from locators.category_locators import CategoryLocators
from utilities.logger import get_logger
from locators.common_locators import CommonLocators
from selenium.webdriver.common.keys import Keys
from pages.base_page import BasePage
from pages.app.app_page import AppPage
from pages.home.home_page import HomePage

class CommonAction(BasePage):
    """로그인·상품 등 모든 사용자 여정의 홈 진입 절차."""
    logger = get_logger(__name__)

    def __init__(self, driver, settings):
        """네이티브 및 WebView 페이지 객체를 재사용한다."""
        super().__init__(driver, settings)
        self.common_locators = CommonLocators()
        self.category_locator = CategoryLocators()
        # self.app_page = AppPage(self.driver, self.settings)
        # self.home_page = HomePage(self.driver, self.settings)


    def logo_click(self):
        """로고 클릭 → 홈 복귀."""
        try:
            self.switch_to_webview()
            self.wait_hidden(self.common_locators.loading)
            self.element_by_click(self.common_locators.logo)
            self.logger.info("로고 클릭 → 홈 복귀 성공")

        except Exception:
            self.logger.exception("로고 클릭/로딩 대기 실패: %s", self.common_locators.logo)
            raise


    def category_click(self, prd_category):
        """ 카테고리 클릭 (홈, 카테고리 사용 가능) """
        try:
            # 카테고리 값이 비어 있으면 엉뚱한 로케이터가 만들어져 클릭에서 타임아웃 난다
            self.switch_to_webview()
            category_keyword = self.category_locator.category(prd_category)

            self.element_by_click(category_keyword)
            self.wait_hidden(self.common_locators.loading)
            self.logger.info("카테고리 클릭 성공: category=%s", prd_category)

            # API 검증에서 재사용할 수 있도록 선택된 카테고리 slug 반환
            return prd_category

        except Exception:
            self.logger.exception("카테고리 클릭 실패: category=%r, locator=%s", prd_category, self.category_locator.category(prd_category))
            raise


    def get_product_search(self, target_prd_name):
        """ 상품 검색 (홈, 카테고리 사용 가능) """
        try:
            # fill() 은 문자열만 받는다 → 숫자/None 이면 여기서 에러가 나고 값이 로그에 남는다
            self.switch_to_webview()
            self.input_text(self.common_locators.search, target_prd_name)
            self.press_key(self.common_locators.search, Keys.ENTER)
            self.wait_hidden(self.common_locators.loading)
            self.logger.info("상품 검색 성공: keyword=%s", target_prd_name)

            return target_prd_name


        except Exception:
            self.logger.exception("상품 검색 실패: keyword=%r", target_prd_name)
            raise


    def product_display(self, product_id, section_key=None) -> bool:
        """상품 카드 표시 여부를 반환하고, 조회 오류는 로그에 남긴다."""
        try:
            product_locator = self.common_locators.product_card(product_id, section_key)

            return self.is_displayed(product_locator, timeout=5000)

        except Exception:
            self.logger.exception(
                "상품 표시 여부 확인 실패: 구좌=%s, 상품코드=%s",
                section_key, product_id,
            )
            raise


    def product_select(self, product_id, section_key=None):
        """구좌 또는 카테고리의 지정 상품 카드를 클릭한다."""
        try:

            product_card_locator = self.common_locators.product_card(product_id, section_key)
            # product_card_locator = self.product_display(product_id, section_key)

            self.element_by_click(product_card_locator)

            self.logger.info(
                "클릭한 구좌: %s, 상품코드: %s",
                section_key, product_id,
            )

        except Exception:
            self.logger.exception(
                "상품 클릭 실패: 구좌=%s, 상품코드=%s",
                section_key, product_id,
            )
            raise

    def product_card_values(self, product: dict, section_key=None):
        """필드별 locator 튜플로 상품명·가격과 할인 상품의 할인율·원가를 검증한다."""
        product_id = 0

        try:
            assert isinstance(product, dict), "상품 정보는 딕셔너리여야 합니다."
            product_id = product.get("id", 0)
            context = f"구좌={section_key}, 상품 ID={product_id}"
            discounted = product.get("discount_pct", 0) != 0

            # 필수 값이 누락됐는데 기본값으로 검증되는 상황을 방지한다.
            required_fields = ["id", "name", "price", "discount_pct"]
            if discounted:
                required_fields.append("original_price")

            # 리스트에 있는 요소와 딕셔너리의 키값(product)을 비교
            missing_fields = [
                field for field in required_fields if field not in product
            ]

            assert not missing_fields, f"필수 상품 정보 누락: {missing_fields}, {context}"


            # section_key가 있으면 홈 구좌, 없으면 카테고리 상품 선택자.
            card = self.product_display(product_id, section_key)
            # card = self.common_locators.product_card(product_id, section_key)
            assert card, f"상품 카드가 표시되지 않았습니다: {context}"

            # 요소를 미리 조회하지 않고 필드별 Appium locator 튜플을 보관한다.
            fields = self.common_locators.product_card_fields(product_id, section_key)

            expected_fields = {
                "name": ("상품명", product.get("name", "")),
                "price": (
                    "할인가" if discounted else "판매가",
                    f'{product.get("price", 0):,}원',
                ),
            }

            if discounted:
                expected_fields.update({
                    "discount_pct": (
                        "할인율",
                        f'{product.get("discount_pct", 0)}%',
                    ),
                    "original_price": (
                        "원가",
                        f'{product.get("original_price", 0):,}원',
                    )

                })

            else:
                for field in ("discount_pct", "original_price"):
                    locator = fields.get(field)
                    assert locator is not None, f"로케이터 누락: {field}"
                    # self.check_count(locator, 0)


            field_results = {}

            for field, (label, expected) in expected_fields.items():
                locator = fields.get(field)
                assert locator is not None, f"로케이터 누락: {field}"
                field_value_result = (
                    self.is_displayed(locator) and self.check_text(locator, expected)
                )
                field_results[field] = field_value_result

                self.logger.info(
                    "상품 정보 확인: %s, 필드명=%s(%s), 기대=%r, 결과=%s",
                    context,
                    field,
                    label,
                    expected,
                    field_value_result,
                )

            return field_results

        except Exception:
            self.logger.exception("상품 정보 확인 실패: 구좌=%s, 상품코드=%s", section_key, product_id)
            raise






    # def start_at_home(self) -> None:
    #     """서버 설정 UI와 홈 버튼으로 진입한 뒤 WebView 로딩을 확인한다."""
    #     assert self.app_page.shell_is_displayed(), "앱 네이티브 화면이 표시되지 않았습니다."
    #     self.app_page.connect_server(self.settings.device_base_url)
    #     self.app_page.open_home()
    #     self.home_page.wait_loaded()
    #     assert self.home_page.is_loaded(), "앱 홈 화면이 표시되지 않았습니다."
    #
    # def start_as_guest(self) -> None:
    #     """홈에 진입한 뒤 기존 로그인 상태가 있으면 UI에서 로그아웃한다."""
    #     self.start_at_home()
    #     self.home_page.logout_if_logged_in()
    #     assert self.home_page.guest_is_displayed(), "로그인 전 비회원 상태가 아닙니다."
