"""카테고리 페이지 UI 테스트 (POM 사용)."""
import math
import pytest

from pages.category.category_action import Categoryaction
from tests.base_test import BaseTest
from pages.commons.common_action import CommonAction
from pages.category.category_page import CategoryPage
# from pages.category.category_action import Categoryaction
from pages.category.category_data import Categorydata

from pages.home.home_case import category_cases, category_sort_cases

from utilities.api import ProductApi
from utilities.logger import get_logger

@pytest.mark.usefixtures("initialize_driver")
class TestCategory(BaseTest):# BaseTest 상속 없이도 됨

    logger = get_logger(__name__)

    @pytest.mark.regression
    @pytest.mark.parametrize("category", category_cases())
    def test_category_click(self, api_session, category):
        """카테고리 선택 후 해당 카테고리 상품 목록 API 응답을 검증한다."""
        common_action = CommonAction(self.driver, self.app_settings)
        category_api = ProductApi(api_session, self.app_settings.api_base_url)

        target_category = common_action.category_click(category)
        category_response = category_api.products_by_category(target_category, "id", "asc", 1, 20)

        assert category_response.status_code == 200, "카테고리 상품 목록 api 호출 실패"
        self.logger.info("카테고리 응답 검증 완료: category=%s, 응답 결과: %s", target_category, category_response.status_code)


    @pytest.mark.regression
    @pytest.mark.parametrize("category", category_cases())
    def test_category_sort(self, api_session, category):
        """카테고리 진입 후 지정한 정렬 옵션을 선택하고 상품 목록 표시를 확인한다."""
        category_action = Categoryaction(self.driver, self.app_settings, api_session)
        common_action = CommonAction(self.driver, self.app_settings)

        target_category = common_action.category_click(category)
        result = category_action.category_sort(target_category)

        required_fields = ("total_count", "success_count", "failure_count")
        assert all(field in result for field in required_fields), "정렬 결과에 필요한 개수 정보가 누락되었습니다."

        total_count = result.get("total_count", 0)
        success_count = result.get("success_count", 0)
        failure_count = result.get("failure_count", 0)

        self.logger.info(
            "카테고리 정렬 결과: category=%s, 전체=%s, 성공=%s, 실패=%s",
            target_category, total_count, success_count, failure_count,
        )

    @pytest.mark.regression
    @pytest.mark.parametrize("category", category_cases())
    def test_category_orderable_product_click(self, api_session, category):
        """정렬 네 가지에서 주문 가능한 상품을 클릭하고 상세 API 응답을 검증한다."""
        category_action = Categoryaction(self.driver, self.app_settings, api_session)
        common_action = CommonAction(self.driver, self.app_settings)

        target_category = common_action.category_click(category)
        result = category_action.category_sort_product_click(target_category)

        counts = ("total_count", "success_count", "failure_count")
        assert isinstance(result, dict) and all(
            key in result and type(result.get(key)) is int for key in counts
        ), f"정렬별 상품 클릭 집계가 올바르지 않습니다: category={target_category}, result={result}"

        total_count = result.get("total_count", 0)
        success_count = result.get("success_count", 0)
        failure_count = result.get("failure_count", 0)

        self.logger.info(
            "카테고리 상품 클릭 결과: category=%s, 전체=%s, 성공=%s, 실패=%s",
            target_category, total_count, success_count, failure_count,
        )
        assert total_count == success_count == len(category_sort_cases()) and failure_count == 0, (
            f"정렬별 상품 클릭 검증 실패: category={target_category}, "
            f"전체={total_count}, 성공={success_count}, 실패={failure_count}"
        )

        # result = category_action.category_sort_page_size(target_category, category_action.category_orderable_product_select)
        #
        # total_count = result.get("total_count", 0)
        # success_count = result.get("success_count", 0)
        # failure_count = result.get("failure_count", 0)
        #
        # self.logger.info(
        #     "카테고리 상품 클릭 결과: category=%s, 전체=%s, 성공=%s, 실패=%s",
        #     target_category, total_count, success_count, failure_count,
        # )









    # @pytest.mark.regression
    # @pytest.mark.parametrize("page_size", [20, 40, 50], ids=["20개", "40개", "50개"])
    # @pytest.mark.parametrize("category", category_cases())
    # def test_category_page_size(self, category, page_size):
    #     """페이지당 20/40/50개 선택 시 API와 화면에 표시되는 상품 수를 검증한다."""
    #     category_data = Categorydata(self.page, self.base_url)
    #     category_page = CategoryPage(self.page, self.base_url)
    #     common_action = Commonaction(self.page, self.base_url)
    #     category_api = ProductApi(self.api)
    #
    #     target_category = common_action.category_click(category)
    #     category_page.select_product_size(page_size)
    #
    #     category_response = category_api.products_by_category(target_category, "id", "asc", 1, page_size)
    #
    #     assert category_response.status == 200, "페이지당 상품 수 변경 후 목록 api 호출 실패"
    #     assert math.ceil(category_data.get_page_info(category, page_size).get("product_total", 0) / page_size) == category_data.get_page_info(category, page_size).get("total_pages", 0), f"페이지당 {page_size}개 선택값 또는 API·화면 상품 수가 일치하지 않음"
    #     self.logger.info("카테고리 상품 갯수 응답 검증 완료: category=%s, 페이지당 상품수=%s, 응답 결과=%s", target_category, page_size, category_response.status)
    #
    #
    # @pytest.mark.regression
    # @pytest.mark.parametrize("category", category_cases())
    # def test_category_sort(self, category):
    #     """카테고리 진입 후 지정한 정렬 옵션을 선택하고 상품 목록 표시를 확인한다."""
    #     category_page = CategoryPage(self.page, self.base_url)
    #     category_action = Categoryaction(self.page, self.base_url)
    #     common_action = Commonaction(self.page, self.base_url)
    #
    #     target_category = common_action.category_click(category)
    #     result = category_action.category_sort(target_category)
    #
    #     required_fields = ("total_count", "success_count", "failure_count")
    #     assert all(field in result for field in required_fields), "정렬 결과에 필요한 개수 정보가 누락되었습니다."
    #
    #     total_count = result.get("total_count", 0)
    #     success_count = result.get("success_count", 0)
    #     failure_count = result.get("failure_count", 0)
    #
    #     self.logger.info(
    #         "카테고리 정렬 결과: category=%s, 전체=%s, 성공=%s, 실패=%s",
    #         target_category, total_count, success_count, failure_count,
    #     )
    #
    # @pytest.mark.regression
    # @pytest.mark.parametrize("category", category_cases())
    # def test_category_orderable_product_click(self, category):
    #     """카테고리 진입 후 지정한 정렬 옵션을 선택하고 주문 가능한 상품을 클릭 한다"""
    #     category_page = CategoryPage(self.page, self.base_url)
    #     category_action = Categoryaction(self.page, self.base_url)
    #     common_action = Commonaction(self.page, self.base_url)
    #
    #     target_category = common_action.category_click(category)
    #     result = category_action.category_sort_page_size(target_category, category_action.category_orderable_product_select)
    #
    #     total_count = result.get("total_count", 0)
    #     success_count = result.get("success_count", 0)
    #     failure_count = result.get("failure_count", 0)
    #
    #     self.logger.info(
    #         "카테고리 상품 클릭 결과: category=%s, 전체=%s, 성공=%s, 실패=%s",
    #         target_category, total_count, success_count, failure_count,
    #     )
    #
    # @pytest.mark.regression
    # @pytest.mark.parametrize("category", category_cases())
    # def test_category_soldout_product_click(self, category):
    #     """카테고리 진입 후 지정한 정렬 옵션을 선택하고 품절한 상품을 클릭 한다"""
    #     category_page = CategoryPage(self.page, self.base_url)
    #     common_action = Commonaction(self.page, self.base_url)
    #     category_action = Categoryaction(self.page, self.base_url)
    #
    #     target_category = common_action.category_click(category)
    #     result = category_action.category_sort_page_size(target_category, category_action.category_soldout_product_select)
    #
    #     total_count = result.get("total_count", 0)
    #     success_count = result.get("success_count", 0)
    #     failure_count = result.get("failure_count", 0)
    #
    #     self.logger.info(
    #         "카테고리 상품 클릭 결과: category=%s, 전체=%s, 성공=%s, 실패=%s",
    #         target_category, total_count, success_count, failure_count,
    #     )
    #
    # @pytest.mark.regression
    # @pytest.mark.parametrize("category", category_cases())
    # def test_category_orderable_product_value_check(self, category):
    #     """카테고리 진입 후 지정한 정렬 옵션을 선택하고 상품 목록 표시를 확인한다."""
    #     category_page = CategoryPage(self.page, self.base_url)
    #     category_action = Categoryaction(self.page, self.base_url)
    #     common_action = Commonaction(self.page, self.base_url)
    #
    #     target_category = common_action.category_click(category)
    #     results = category_action.verify_category_product_info(target_category, "id", "asc", 20)
    #
    #     assert results and all(results.values()), \
    #         f"구좌 상품 정보 불일치: 카테고리={category}, 결과={results}"
    #
    #
    #
    # @pytest.mark.regression
    # @pytest.mark.parametrize("category", category_cases())
    # def test_category_soldout_product_value_check(self, category):
    #     """카테고리 진입 후 지정한 정렬 옵션을 선택하고 상품 목록 표시를 확인한다."""
    #     category_page = CategoryPage(self.page, self.base_url)
    #     category_action = Categoryaction(self.page, self.base_url)
    #     common_action = Commonaction(self.page, self.base_url)
    #
    #     target_category = common_action.category_click(category)
    #     results = category_action.verify_category_product_info(target_category, "id", "asc", 20, "soldout")
    #
    #     assert results and all(results.values()), \
    #         f"구좌 상품 정보 불일치: 카테고리={category}, 결과={results}"
