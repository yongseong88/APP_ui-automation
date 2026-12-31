"""카테고리 상품 선택 및 API 응답 검증 액션."""

import random

from locators.common_locators import CommonLocators
from pages.base_page import BasePage
from pages.category.category_page import CategoryPage
from pages.category.category_data import Categorydata
from pages.commons.common_action import CommonAction
from utilities.logger import get_logger
from utilities.api import ProductApi
# from locators import ProductLocators, BaseLocators


class Categoryaction(BasePage):
    logger = get_logger(__name__)

    def __init__(self, driver, settings, api_session):
        """카테고리 동작에 사용할 페이지·데이터·API·로거를 연결한다."""
        super().__init__(driver, settings)
        self.common_locator = CommonLocators()
        self.category_page = CategoryPage(self.driver, self.settings)
        self.category_data = Categorydata(api_session, self.settings)
        self.common_action = CommonAction(self.driver, self.settings)
        self.category_api = self.category_data.product_api

    def category_orderable_product_select(self, category: str, sort_key: str, order_value: str) -> int:
        """주문 가능한 상품의 페이지로 이동해 선택한 상품을 클릭한다."""
        self.switch_to_webview()
        self.wait_hidden(self.common_locator.loading)
        target_product_page, target_items = self.category_data.get_random_orderable_item(
            category, sort_key, order_value
        )
        assert type(target_product_page) is int and target_product_page > 0, (
            f"상품 페이지가 올바르지 않습니다: {target_product_page!r}"
        )
        target_product_id = target_items.get("id", 0)
        target_product_name = target_items.get("name", "")

        # 재시도에서도 동일한 상품과 정렬을 검증한다.
        max_attempts = 3
        for attempt in range(1, max_attempts + 1):
            try:
                if attempt > 1:
                    self.common_action.category_click(category)
                    self.category_page.select_sort(f"{sort_key}:{order_value}")

                self.category_page.scroll_to_product(target_product_id, target_product_page)
                assert self.category_page.category_product_display(target_product_id), (
                    f"상품 카드가 화면에 완전히 표시되지 않았습니다: 상품코드={target_product_id}"
                )
                self.common_action.product_select(target_product_id)
                assert self.check_path(f"/product/{target_product_id}"), (
                    f"상품 상세 경로 불일치: 상품코드={target_product_id}"
                )
                self.logger.info(
                    "상품 선택 성공: 상품코드=%s, 상품명=%s, API 페이지=%s",
                    target_product_id, target_product_name, target_product_page,
                )
                return target_product_id
            except Exception:
                self.logger.exception(
                    "상품 클릭 실패: 시도=%s/%s, 카테고리=%s, 정렬=%s:%s, 상품코드=%s, 상품명=%s",
                    attempt, max_attempts, category, sort_key, order_value, target_product_id, target_product_name,
                )
                if attempt == max_attempts:
                    raise

    def category_sort(self, category) -> dict:
        """정렬별 API 응답을 수집하고 성공·실패 목록과 개수를 반환한다."""
        sort_method = "정렬 준비"
        status_result = []

        try:
            sort_cases = [
                self.category_page.price_asc_sort,
                self.category_page.price_desc_sort,
                self.category_page.name_asc_sort,
                self.category_page.default_sort,
            ]

            for sort_action in sort_cases:
                sort_method = sort_action.__name__
                sort_key, order = sort_action()

                category_sort_response = self.category_api.products_by_category(
                    category, sort_key, order, 1, 20
                )
                status_result.append(category_sort_response)

                self.logger.info(
                    "카테고리 정렬 API 응답: category=%s, 정렬=%s_%s, status=%s",
                    category, sort_key, order, category_sort_response.status_code,
                )

            success = [
                response for response in status_result
                if response.status_code == 200
            ]

            failure = [
                response for response in status_result
                if response.status_code != 200
            ]

            self.logger.info(
                "카테고리 정렬 결과: 전체=%s, 성공=%s, 실패=%s",
                len(status_result), len(success), len(failure),
            )

            return {
                "success": success,
                "failure": failure,
                "total_count": len(status_result),
                "success_count": len(success),
                "failure_count": len(failure),
            }

        except Exception:
            self.logger.exception(
                "카테고리 정렬 실패: category=%s, 메서드=%s",
                category, sort_method,
            )
            raise






    def category_sort_product_click(self, category) -> dict:
        """정렬별 API 응답을 수집하고 성공·실패 목록과 개수를 반환한다."""
        sort_method = "정렬 준비"
        status_result = []

        try:
            sort_cases = [
                self.category_page.default_sort,
                self.category_page.price_asc_sort,
                self.category_page.price_desc_sort,
                self.category_page.name_asc_sort
            ]


            for sort_action in sort_cases:
                sort_method = sort_action.__name__
                sort_key, order_value = sort_action()
                click_product_id = self.category_orderable_product_select(category, sort_key, order_value)
                category_product_response = self.category_api.product_detail(click_product_id)
                status_result.append(category_product_response)
                product_body = category_product_response.json()
                self.logger.info(
                    "카테고리 상품 클릭 API 응답: category=%s, 정렬=%s_%s, 상품코드=%s 상품명=%s, status=%s",
                    category, sort_key, order_value, click_product_id, product_body.get("name", ""),
                    category_product_response.status_code,
                )

                self.common_action.category_click(category)



            success = [
                response for response in status_result
                if response.status_code == 200
            ]

            failure = [
                response for response in status_result
                if response.status_code != 200
            ]

            self.logger.info(
                "카테고리 상품 클릭 결과: 전체=%s, 성공=%s, 실패=%s",
                len(status_result), len(success), len(failure),
            )

            return {
                "success": success,
                "failure": failure,
                "total_count": len(status_result),
                "success_count": len(success),
                "failure_count": len(failure),
                "target_id": click_product_id
            }


        except Exception:
            self.logger.exception(
                "카테고리 정렬 실패: category=%s, 메서드=%s",
                category, sort_method,
            )
            raise











#
#     def category_soldout_product_select(self, category: str, sort_key: str, order_value, page_size) -> dict:
#         # self.common_action.category_click(category)
#         target_product_page, target_items = self.category_data.get_random_orderable_item(category, sort_key, order_value, page_size)
#         target_product_id = target_items.get("id")
#
#         if target_product_page > 1:
#             self.category_page.page_number_click(target_product_page)
#
#         self.common_action.product_select(target_product_id)
#         return target_product_id
#
#     def category_sort(self, category) -> dict:
#         """정렬별 API 응답을 수집하고 성공·실패 목록과 개수를 반환한다."""
#         sort_method = "정렬 준비"
#         status_result = []
#
#         try:
#             sort_cases = [
#                 self.category_page.price_asc_sort,
#                 self.category_page.price_desc_sort,
#                 self.category_page.name_asc_sort,
#                 self.category_page.default_sort,
#             ]
#
#             for sort_action in sort_cases:
#                 sort_method = sort_action.__name__
#                 sort_key, order = sort_action()
#
#                 category_sort_response = self.category_api.products_by_category(
#                     category, sort_key, order, 1, 20
#                 )
#                 status_result.append(category_sort_response)
#
#                 self.logger.info(
#                     "카테고리 정렬 API 응답: category=%s, 정렬=%s_%s, status=%s",
#                     category, sort_key, order, category_sort_response.status,
#                 )
#
#             success = [
#                 response for response in status_result
#                 if response.status == 200
#             ]
#             failure = [
#                 response for response in status_result
#                 if response.status != 200
#             ]
#
#             self.logger.info(
#                 "카테고리 정렬 결과: 전체=%s, 성공=%s, 실패=%s",
#                 len(status_result), len(success), len(failure),
#             )
#
#             return {
#                 "success": success,
#                 "failure": failure,
#                 "total_count": len(status_result),
#                 "success_count": len(success),
#                 "failure_count": len(failure),
#             }
#
#         except Exception:
#             self.logger.exception(
#                 "카테고리 정렬 실패: category=%s, 메서드=%s",
#                 category, sort_method,
#             )
#             raise
#
#
#     def category_sort_page_size(self, category, product_action) -> dict:
#         """정렬별 API 응답을 수집하고 성공·실패 목록과 개수를 반환한다."""
#         sort_method = "정렬 준비"
#         status_result = []
#
#         try:
#             sort_cases = [
#                 self.category_page.default_sort,
#                 self.category_page.price_asc_sort,
#                 self.category_page.price_desc_sort,
#                 self.category_page.name_asc_sort
#             ]
#
#             product_size = [20, 40, 50]
#
#
#             for sort_action in sort_cases:
#                 sort_method = sort_action.__name__
#
#                 for page_size in product_size:
#                     sort_key, order_value = sort_action()
#                     self.category_page.select_product_size(page_size)
#                     click_product_id = product_action(category, sort_key, order_value, page_size)
#                     category_product_response = self.category_api.product_detail(click_product_id)
#
#                     status_result.append(category_product_response)
#                     product_body = category_product_response.json()
#                     self.logger.info(
#                         "카테고리 상품 클릭 API 응답: category=%s, 정렬=%s_%s, 상품 노출 갯수=%s, 상품코드=%s 상품명=%s, status=%s",
#                         category, sort_key, order_value, page_size, click_product_id, product_body.get("name", ""), category_product_response.status,
#                     )
#
#                     self.common_action.category_click(category)
#
#             success = [
#                 response for response in status_result
#                 if response.status == 200
#             ]
#
#             failure = [
#                 response for response in status_result
#                 if response.status != 200
#             ]
#
#             self.logger.info(
#                 "카테고리 상품 클릭 결과: 전체=%s, 성공=%s, 실패=%s",
#                 len(status_result), len(success), len(failure),
#             )
#
#             return {
#                 "success": success,
#                 "failure": failure,
#                 "total_count": len(status_result),
#                 "success_count": len(success),
#                 "failure_count": len(failure),
#                 "target_id": click_product_id
#             }
#
#         except Exception:
#             self.logger.exception(
#                 "카테고리 정렬 실패: category=%s, 메서드=%s",
#                 category, sort_method,
#             )
#             raise
#
#     def verify_category_product_info(self, category: str, sort_key: str, order_value: str, page_size: int, product_value=None) -> dict[
#         str, bool]:
#         """카테고리의 임의 상품 하나를 찾아 필드별 검증 결과를 반환한다."""
#         attempt = 0
#         max_attempts = 3
#
#         # 상품은 한 번만 선택하며 재시도에서도 같은 상품을 검증한다.
#
#         if product_value is None:
#             target_product_page, category_product_dict = self.category_data.get_random_orderable_item(category, sort_key, order_value, page_size)
#         else:
#             target_product_page, category_product_dict = self.category_data.get_random_sold_out_item(category, sort_key, order_value, page_size)
#
#
#         # target_product_page, category_product_dict = product_value(category, sort_key, order_value, page_size)
#         #
#
#         assert (type(target_product_page) is int and target_product_page > 0), f"상품 페이지 번호가 올바르지 않습니다: {target_product_page!r}"
#
#         assert isinstance(category_product_dict, dict), \
#             f"상품 정보는 딕셔너리여야 합니다: 카테고리={category}"
#         assert "id" in category_product_dict, \
#             f"상품 ID가 누락되었습니다: 카테고리={category}"
#
#         target_product_id = category_product_dict.get("id", 0)
#         assert type(target_product_id) is int and target_product_id > 0, f"상품 ID가 올바르지 않습니다: {target_product_id!r}"
#
#         while attempt < max_attempts:
#             attempt += 1
#
#             try:
#                 # 카테고리에 다시 진입하여 첫 페이지부터 시작한다.
#                 self.wait_loaded(self.base_locator.loading)
#
#                 # 화면 조건을 API 조회 조건과 동일하게 맞춘다.
#                 self.category_page.product_sort(sort_key, order_value)
#                 self.wait_loaded(self.base_locator.loading)
#
#                 self.category_page.select_product_size(page_size)
#                 self.wait_loaded(self.base_locator.loading)
#
#                 if target_product_page > 1:
#                     self.category_page.page_number_click(target_product_page)
#                     self.wait_loaded(self.base_locator.loading)
#
#                 assert self.common_action.product_display(target_product_id), (
#                     f"상품 카드가 표시되지 않았습니다: "
#                     f"카테고리={category}, 페이지={target_product_page}, "
#                     f"상품코드={target_product_id}"
#                 )
#
#                 field_value_results = (
#                     self.common_action.product_card_values(
#                         category_product_dict
#                     )
#                 )
#
#                 self.logger.info(
#                     "카테고리 상품 정보 검증 결과: "
#                     "카테고리=%s, 페이지=%s, 상품코드=%s, 결과=%s",
#                     category,
#                     target_product_page,
#                     target_product_id,
#                     field_value_results,
#                 )
#
#                 return field_value_results
#
#             except Exception:
#                 self.logger.exception(
#                     "카테고리 상품 정보 검증 중 오류: "
#                     "시도=%s/%s, 카테고리=%s, 페이지=%s, 상품코드=%s",
#                     attempt,
#                     max_attempts,
#                     category,
#                     target_product_page,
#                     target_product_id,
#                 )
#
#                 if attempt == max_attempts:
#                     raise
#
#
#
#
#
#
#
#
#     # def category_valid_check(self, response, target_category) -> bool:
#     #     """응답의 모든 상품이 선택한 카테고리인지 검증."""
#     #     try:
#     #         items = self.category_data.get_items(response)
#     #         assert all("category" in item for item in items), "상품 응답에 category 키가 없음"
#     #         # 어떤 카테고리가 섞였는지 알아야 원인 파악이 되므로 실제 값도 메시지에 남긴다
#     #         assert all(item.get("category", "") == target_category for item in items), \
#     #             f"선택한 카테고리와 다른 상품이 응답에 포함됨: 기대={target_category}, 실제={sorted({item.get('category', '') for item in items})}"
#     #
#     #         logger.info("카테고리 응답 검증 완료: category=%s, count=%s", target_category, len(items))
#     #         return True
#     #
#     #     except AssertionError:
#     #         logger.exception("카테고리 응답 검증 실패: category=%s", target_category)
#     #         return False
#     #
#     #     except Exception:
#     #         # 응답 파싱 실패, 키 구조 변경 등은 검증 결과로 볼 수 없으므로 재던짐
#     #         logger.exception("카테고리 응답 검증 중 오류: category=%s", target_category)
#     #         raise
#
#
#
#     # def category_product_click(self, category: str, excluded_ids=(), max_price: int | None = None) -> dict:
#     #     """카테고리 진입 후 현재 화면의 구매 가능한 상품을 선택해 상세로 이동한다."""
#     #     self.common_action.category_click(category)
#     #     self.assert_url(f"{self.base_url}/category/{category}")
#     #
#     #     product_ids = [
#     #         product_id for product_id in self.category_page.get_available_product_ids()
#     #         if product_id not in excluded_ids
#     #     ]
#     #
#     #     if max_price is not None:
#     #         # 카테고리 진입 직후 기본 목록(첫 페이지 20개)과 화면 상품 ID를 교차 확인한다.
#     #         response = ProductApi(self.page.request).products_by_category(category, "id", "asc", 1, 20)
#     #         assert response.status == 200, "카테고리 상품 가격 조회 실패"
#     #         page_info = self.category_data.get_page_info(response)
#     #         assert self.category_valid_check(response, category), "다른 카테고리 상품이 포함되어 있습니다."
#     #         items = page_info.get("items", [])
#     #         for item in items:
#     #             assert {"id", "price"}.issubset(item) and type(item.get("price", 0)) is int, \
#     #                 "카테고리 상품 가격 정보가 없습니다."
#     #         affordable_ids = {
#     #             item.get("id", 0) for item in items if 0 < item.get("price", 0) <= max_price
#     #         }
#     #         product_ids = [product_id for product_id in product_ids if product_id in affordable_ids]
#     #     assert product_ids, f"현재 페이지에 구매 가능한 상품이 없습니다: 카테고리={category}"
#     #     product_id = random.choice(product_ids)
#     #
#     #     self.common_action.product_select(product_id)
#     #     self.assert_url(f"{self.base_url}/product/{product_id}")
#     #     self.wait_visible(ProductLocators.detail)
#     #     logger.info(
#     #         "카테고리 상품 선택 성공: 카테고리=%s, 상품코드=%s",
#     #         category, product_id,
#     #     )
#     #     return {"target_product_code": product_id}
#     #
#     # def page_size_valid_check(self, response, page_size: int) -> bool:
#     #     """API 반환 개수와 페이지당 선택값, 실제 화면 카드 수를 교차 검증한다."""
#     #     try:
#     #         page_info = self.category_data.get_page_info(response)
#     #         items = page_info.get("items", [])
#     #         total = page_info.get("total", 0)
#     #         actual_size = page_info.get("page_size", 0)
#     #         actual_page = page_info.get("page", 0)
#     #
#     #         assert actual_size == page_size, \
#     #             f"API 페이지당 개수 불일치: 기대={page_size}, 실제={actual_size}"
#     #         assert actual_page == 1, \
#     #             f"페이지당 개수 선택 후 첫 페이지가 아닙니다: 실제={actual_page}"
#     #
#     #         # 전체 상품이 선택한 개수보다 적으면 전체 상품 수만큼 표시되어야 한다.
#     #         expected_count = min(page_size, total)
#     #         assert len(items) == expected_count, \
#     #             f"API 상품 수 불일치: 기대={expected_count}, 실제={len(items)}"
#     #
#     #         self.category_page.check_page_size_display(page_size, expected_count, total)
#     #         logger.info(
#     #             "페이지당 상품 수 검증 완료: 선택=%s, 노출=%s, 전체=%s",
#     #             page_size, expected_count, total,
#     #         )
#     #         return True
#     #
#     #     except AssertionError:
#     #         logger.exception("페이지당 상품 수 검증 실패: 선택=%s", page_size)
#     #         return False
#     #
#     #     except Exception:
#     #         logger.exception("페이지당 상품 수 검증 중 오류: 선택=%s", page_size)
#     #         raise
#     #
#     # def pagination_valid_check(self, response, page_number: int, page_size: int) -> bool:
#     #     """이동한 페이지의 메타데이터, 상품 개수·ID·순서와 탐색 버튼 상태를 검증한다."""
#     #     try:
#     #         page_info = self.category_data.get_page_info(response)
#     #         total = page_info.get("total", 0)
#     #         total_pages = page_info.get("total_pages", 0)
#     #         items = page_info.get("items", [])
#     #
#     #         assert 1 <= page_number <= total_pages, \
#     #             f"기대 페이지가 범위를 벗어났습니다: 페이지={page_number}, 전체={total_pages}"
#     #         assert page_info.get("page", 0) == page_number, \
#     #             f"API 페이지 번호 불일치: 기대={page_number}, 실제={page_info.get('page', 0)}"
#     #         assert page_info.get("page_size", 0) == page_size, \
#     #             f"API 페이지당 개수 불일치: 기대={page_size}, 실제={page_info.get('page_size', 0)}"
#     #
#     #         remaining = total - (page_number - 1) * page_size
#     #         expected_count = min(page_size, max(0, remaining))
#     #         assert len(items) == expected_count, \
#     #             f"API 페이지 상품 수 불일치: 페이지={page_number}, 기대={expected_count}, 실제={len(items)}"
#     #
#     #         product_ids = []
#     #         for item in items:
#     #             assert isinstance(item, dict) and "id" in item, "상품 ID가 누락되었습니다."
#     #             product_id = item.get("id", 0)
#     #             assert type(product_id) is int and product_id > 0, \
#     #                 f"상품 ID가 올바르지 않습니다: {product_id!r}"
#     #             product_ids.append(product_id)
#     #         assert len(product_ids) == len(set(product_ids)), "페이지 안에 중복 상품이 있습니다."
#     #
#     #         self.category_page.check_page_size_display(page_size, expected_count, total)
#     #         self.category_page.check_pagination_display(page_number, page_size, total_pages, product_ids)
#     #         logger.info(
#     #             "페이지 이동 검증 완료: 페이지=%s/%s, 페이지당=%s, 노출=%s",
#     #             page_number, total_pages, page_size, expected_count,
#     #         )
#     #         return True
#     #
#     #     except AssertionError:
#     #         logger.exception("페이지 이동 검증 실패: 페이지=%s, 페이지당=%s", page_number, page_size)
#     #         return False
#     #
#     #     except Exception:
#     #         logger.exception("페이지 이동 검증 중 오류: 페이지=%s, 페이지당=%s", page_number, page_size)
#     #         raise
#     #
#     # # def get_items(self, response) -> list:
#     # #     """
#     # #         응답 바디에서 상품 목록(items)을 꺼낸다.
#     # #         items 키가 없으면 AssertionError → 호출한 검증 함수가 False 를 돌려준다.
#     # #     """
#     # #     body = response.json()
#     # #     assert "items" in body, "응답 바디에 items 키가 없음"
#     # #
#     # #     return body.get("items", [])
#     #
#     #
#     # def category_valid_check(self, response, target_category) -> bool:
#     #     """응답의 모든 상품이 선택한 카테고리인지 검증."""
#     #     try:
#     #         items = self.category_data.get_items(response)
#     #         assert all("category" in item for item in items), "상품 응답에 category 키가 없음"
#     #         # 어떤 카테고리가 섞였는지 알아야 원인 파악이 되므로 실제 값도 메시지에 남긴다
#     #         assert all(item.get("category", "") == target_category for item in items), \
#     #             f"선택한 카테고리와 다른 상품이 응답에 포함됨: 기대={target_category}, 실제={sorted({item.get('category', '') for item in items})}"
#     #
#     #         logger.info("카테고리 응답 검증 완료: category=%s, count=%s", target_category, len(items))
#     #         return True
#     #
#     #     except AssertionError:
#     #         logger.exception("카테고리 응답 검증 실패: category=%s", target_category)
#     #         return False
#     #
#     #     except Exception:
#     #         # 응답 파싱 실패, 키 구조 변경 등은 검증 결과로 볼 수 없으므로 재던짐
#     #         logger.exception("카테고리 응답 검증 중 오류: category=%s", target_category)
#     #         raise
#     #
#     #
#     #
#     # def sort_all_valid_check(self, target_category: str) -> bool:
#     #     """카테고리 진입 후 기본 20개 목록에서 정렬 4종의 API·화면 순서를 검증한다."""
#     #     category_api = ProductApi(self.page.request)
#     #     sort_cases = [
#     #         ("기본순", self.category_page.default_sort, "id", "asc"),
#     #         ("낮은 가격순", self.category_page.price_asc_sort, "price", "asc"),
#     #         ("높은 가격순", self.category_page.price_desc_sort, "price", "desc"),
#     #         ("이름순", self.category_page.name_asc_sort, "name", "asc"),
#     #     ]
#     #
#     #     for sort_name, select_sort, field, order in sort_cases:
#     #         context = f"카테고리={target_category}, 정렬={sort_name}"
#     #         logger.info("정렬 검증 시작: %s", context)
#     #         select_sort()
#     #
#     #         category_response = category_api.products_by_category(
#     #             target_category, field, order, 1, 20,
#     #         )
#     #         assert category_response.status == 200, f"상품 목록 api 호출 실패: {context}"
#     #         assert self.category_valid_check(category_response, target_category), \
#     #             f"선택한 카테고리와 다른 상품이 응답에 포함됨: {context}"
#     #         assert self.sort_valid_check(category_response, field, reverse=order == "desc"), \
#     #             f"API 상품 정렬이 올바르지 않음: {context}"
#     #         assert self.pagination_valid_check(category_response, 1, 20), \
#     #             f"화면 상품 순서 또는 페이지 정보가 API와 다름: {context}"
#     #         logger.info("정렬 검증 완료: %s", context)
#     #
#     #     return True
#     #
#     # def sort_valid_check(self, response, field: str, reverse: bool = False) -> bool:
#     #     """품절 상품의 후순위 배치와 각 그룹의 필드 정렬을 검증한다."""
#     #     order = "내림차순" if reverse else "오름차순"
#     #
#     #     try:
#     #         items = self.category_data.get_items(response)
#     #         assert all(isinstance(item, dict) and {field, "sold_out"}.issubset(item) for item in items), \
#     #             f"상품 응답에 {field} 또는 sold_out 키가 없음"
#     #         sold_out_flags = [item.get("sold_out", None) for item in items]
#     #         assert all(type(sold_out) is bool for sold_out in sold_out_flags), "품절 여부가 bool이 아님"
#     #         assert sold_out_flags == sorted(sold_out_flags), "품절 상품 뒤에 판매 가능한 상품이 있음"
#     #
#     #         field_default = "" if field == "name" else 0
#     #         for sold_out in (False, True):
#     #             values = [
#     #                 item.get(field, field_default) for item in items
#     #                 if item.get("sold_out", None) is sold_out
#     #             ]
#     #             assert values == sorted(values, reverse=reverse), \
#     #                 f"{field}이(가) {order}으로 정렬되지 않음: 품절={sold_out}, 값={values}"
#     #
#     #         logger.info("정렬 검증 완료: field=%s, order=%s, count=%s", field, order, len(items))
#     #         return True
#     #
#     #
#     #     except AssertionError:
#     #         logger.exception("정렬 검증 실패: field=%s, order=%s", field, order)
#     #         return False
#     #
#     #     except Exception:
#     #         logger.exception("정렬 검증 중 오류: field=%s, order=%s", field, order)
#     #         raise
#
#
# ###################### category_valid_check 대체 가능 아래 코드 노 필요 ####################################
#
# def id_asc_check(self, response) -> bool:
#     """기본순: id 오름차순 검증."""
#     return self.sort_valid_check(response, "id")
#
#
# def price_asc_check(self, response) -> bool:
#     """낮은 가격순: price 오름차순 검증."""
#     return self.sort_valid_check(response, "price")
#
#
# def price_desc_check(self, response) -> bool:
#     """높은 가격순: price 내림차순 검증."""
#     return self.sort_valid_check(response, "price", reverse=True)
#
#
# def name_asc_check(self, response) -> bool:
#     """이름순: name 오름차순 검증."""
#     return self.sort_valid_check(response, "name")
