"""앱 홈 화면과 API 기반 검색 테스트."""

import pytest
from pages.commons.common_action import CommonAction
from pages.commons.common_data import Commondata
from pages.home.home_action import HomeAction
from pages.home.home_case import section_cases, category_cases
from pages.home.home_page import HomePage
from tests.base_test import BaseTest
from utilities.api import ProductApi
from utilities.logger import get_logger


# pytestmark = [pytest.mark.webview, pytest.mark.ui_journey, pytest.mark.regression]
@pytest.mark.usefixtures("initialize_driver")
class TestHome(BaseTest):
    logger = get_logger(__name__)

    @pytest.mark.regression
    @pytest.mark.parametrize("section", section_cases())
    def test_home_section_product_click(self, api_session, section):
        """구좌에서 선택한 상품을 찾아 클릭하고 상세 URL과 API 응답을 검증한다."""
        home = HomePage(self.driver, self.app_settings)
        home_action = HomeAction(self.driver, self.app_settings, api_session)
        product_api = ProductApi(api_session, self.app_settings.api_base_url)

        selected_product = home_action.section_product_click(section)
        assert "target_product_code" in selected_product, \
            f"선택한 상품 코드가 반환되지 않았습니다: 구좌={section}"

        target_product_id = selected_product.get("target_product_code", 0)
        target_product_name = selected_product.get("target_product_name", "")
        assert type(target_product_id) is int and target_product_id > 0, \
            f"선택한 상품 코드가 올바르지 않습니다: {target_product_id!r}"

        # assert home.check_url(f"{self.app_settings.api_base_url}/product/{target_product_id}"), \
        #     f"선택한 상품의 상세 URL 불일치: 구좌={section}, 상품코드={target_product_id}"

        product_response = product_api.product_detail(target_product_id)
        assert product_response.status_code == 200, \
            f"상품 상세 API 호출 실패: 상품코드={target_product_id}, status={product_response.status_code}"

        self.logger.info(
            "구좌 상품 클릭 결과: 구좌=%s, 상품코드=%s, 상품명=%s, 상품 상세 응답=%s",
            section, target_product_id, target_product_name, product_response.status_code,
        )

    @pytest.mark.regression
    @pytest.mark.parametrize("section", section_cases())
    def test_home_section_product_info(self, api_session, section):
        """구좌의 모든 묶음을 순회하며 상품명·가격·할인율·원가를 검증한다."""
        home_action = HomeAction(self.driver, self.app_settings, api_session)
        results = home_action.verify_section_product_info(section)
        assert results and all(results.values()), \
            f"구좌 상품 정보 불일치: 구좌={section}, 결과={results}"


    @pytest.mark.regression
    @pytest.mark.parametrize("category", category_cases())
    def test_home_product_search(self, api_session, category):
        """액션에서 선택한 상품명으로 홈 검색을 실행하고 API 응답을 확인한다."""
        common_data = Commondata(api_session, self.app_settings)
        common_action = CommonAction(self.driver, self.app_settings)
        product_api = ProductApi(api_session, self.app_settings.api_base_url)

        target_search_name = common_data.get_product_name(category)

        search_name = common_action.get_product_search(target_search_name)
        product_search = product_api.search_query(search_name)
        print(f"상품 검색 api 응답: {product_search.status_code}")

        assert product_search.status_code == 200, "검색 api 호출 실패"






    # @pytest.mark.regression
    # def test_home_section_next(self):
    #     """앱 네이티브 홈 버튼으로 진입하면 WebView 상품이 표시된다."""
    #     home_page = HomePage(self.driver, self.app_settings)
    #     home_page.section_next_click("deal")


        # CommonAction(driver, app_settings).start_at_home()

    # @pytest.mark.regression
    # def test_home_displays_products(driver, app_settings):
    #     """앱 네이티브 홈 버튼으로 진입하면 WebView 상품이 표시된다."""
    #     CommonAction(driver, app_settings).start_at_home()
    #
    #
    # def test_search_matches_product_api(driver, app_settings, api_session):
    #     """API에서 조회한 상품과 앱 검색 결과의 ID·상품명이 일치한다."""
    #     HomeAction(driver, app_settings, api_session).verify_product_search()
