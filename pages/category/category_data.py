import random
from utilities.api import SectionApi, ProductApi
import math
from utilities.File_read import Filereadutil
from utilities.logger import get_logger


class Categorydata():
    logger = get_logger(__name__)

    def __init__(self, api_session, settings):
        """공통 HTTP 세션을 사용하는 상품 API 객체를 생성한다."""
        self.product_api = ProductApi(api_session, settings.api_base_url)
        self.section_api = SectionApi(api_session, settings.api_base_url)

    def get_page_info(self, category: str, sort_id, order_value) -> list:
        """첫 페이지 응답을 검증하고 조회 가능한 페이지 번호를 반환한다."""
        response = self.product_api.products_by_category(category, sort_id, order_value, 1, 20)
        assert response.status_code == 200, (
            f"상품 목록 조회 실패: category={category}, 정렬={sort_id}:{order_value}, status={response.status_code}"
        )
        product_info = response.json()
        assert isinstance(product_info, dict), "상품 정보가 dict 타입이 아닙니다"
        assert "total_pages" in product_info, "전체 페이지 정보가 없습니다."
        assert "page_size" in product_info and product_info.get("page_size", 0) == 20, (
            f"요청한 페이지 크기와 다릅니다: {product_info.get('page_size', 0)}"
        )

        total_pages = product_info.get("total_pages", 0)
        assert type(total_pages) is int and total_pages > 0, f"전체 페이지 수가 올바르지 않습니다: {total_pages!r}"

        # 마지막 페이지도 포함하고, 같은 페이지를 중복 조회하지 않는다.
        page_info = list(range(1, total_pages + 1))

        return page_info


    def get_random_orderable_item(self, category: str, sort_key, sort_value) -> tuple[int, dict]:
        """무작위 순서로 페이지를 조회해 주문 가능한 상품과 해당 페이지를 반환한다."""
        target_pages = self.get_page_info(category, sort_key, sort_value)
        random.shuffle(target_pages)

        for target_page in target_pages:
            response = self.product_api.products_by_category(
                category, sort_key, sort_value, target_page, 20
            )
            assert response.status_code == 200, f"상품 조회 실패: page={target_page}, status={response.status_code}"

            body = response.json()
            assert isinstance(body, dict) and "items" in body, "상품 목록에 items 키가 없습니다."

            items = body.get("items", [])
            assert isinstance(items, list), "상품 목록이 리스트가 아닙니다."
            candidates = []
            for product in items:
                assert isinstance(product, dict), "상품 정보가 딕셔너리가 아닙니다."
                assert {"id", "name", "sold_out"}.issubset(product), "상품 ID, 이름, 품절 여부가 누락되었습니다."
                assert isinstance(product.get("sold_out", True), bool), "상품의 sold_out 값은 True 또는 False여야 합니다."
                product_id = product.get("id", 0)
                name = product.get("name", "")
                assert type(product_id) is int and product_id > 0, f"잘못된 상품 ID: {product_id!r}"
                assert isinstance(name, str) and name.strip(), f"잘못된 상품명: {name!r}"
                if product.get("sold_out", True) is False:
                    candidates.append(product)

            if candidates:
                return target_page, random.choice(candidates)


        raise AssertionError(f"주문 가능한 상품이 없습니다: 카테고리={category}")








        # total_product_len = product_info.get("total", 0)
        # product_page_size = product_info.get("page_size", 0)
        #
        # total_pages = math.ceil(total_product_len / product_page_size)
        # assert type(total_pages) is int and total_pages > 0, f"전체 페이지 수가 올바르지 않습니다: {total_pages!r}"
        #
        # # 마지막 페이지도 포함하고, 같은 페이지를 중복 조회하지 않는다.
        # target_pages = list(range(1, 11))
        # # target_pages = list(range(1, total_pages + 1))
        # random.shuffle(target_pages)












        # product_info = self.product_api.products_by_category(category, sort_key, sort_value, 1, 20)
        # assert isinstance(product_info, dict) and "total_pages" in product_info, "전체 페이지 정보가 없습니다."
        #
        # total_pages = product_info.get("total_pages", 0)
        # assert type(total_pages) is int and total_pages > 0, \
        #     f"전체 페이지 수가 올바르지 않습니다: {total_pages!r}"
        #
        # # 마지막 페이지도 포함하고, 같은 페이지를 중복 조회하지 않는다.
        # target_pages = list(range(1, 11))
        # # target_pages = list(range(1, total_pages + 1))
        # random.shuffle(target_pages)
        #
        # for target_page in target_pages:
        #     response = self.product_api.products_by_category(
        #         category, sort_key, sort_value, target_page, page_size
        #     )
        #     assert response.status == 200, \
        #         f"상품 조회 실패: page={target_page}, status={response.status}"
        #
        #     body = response.json()
        #     assert isinstance(body, dict) and "items" in body, \
        #         "상품 목록에 items 키가 없습니다."
        #
        #     items = body.get("items", [])
        #     assert isinstance(items, list), "상품 목록이 리스트가 아닙니다."
        #
        #     for product in items:
        #         assert isinstance(product, dict), "상품 정보가 딕셔너리가 아닙니다."
        #         assert {"id", "name", "sold_out"}.issubset(product), \
        #             "상품 ID, 이름 또는 품절 여부가 누락되었습니다."
        #         assert isinstance(product.get("sold_out", True), bool), \
        #             "상품의 sold_out 값은 True 또는 False여야 합니다."
        #
        #     candidates = [
        #         product for product in items
        #         if product.get("sold_out", True) is False
        #     ]
        #     if not candidates:
        #         continue
        #
        #     target_product = random.choice(candidates)
        #     return target_page, target_product
        #
        #     # return {
        #     #     "id": target_product.get("id", 0),
        #     #     "name": target_product.get("name", ""),
        #     #     "sold_out": target_product.get("sold_out", True),
        #     #     "page_info": target_page,
        #     # }
        #
        # raise AssertionError(f"주문 가능한 상품이 없습니다: 카테고리={category}")








    # def get_page_info(self, category: str, sort_id, order_value, page_size) -> dict:
    #     response = self.product_api.products_by_category(
    #         category, sort_id, order_value, 1, page_size
    #     )
    #     assert response.status_code == 200, \
    #         f"상품 조회 실패: status={response.status_code}"
    #
    #     body = response.json()
    #
    #     return {
    #         "product_total": body.get("total", 0),
    #         "page_size": body.get("page_size", 0),
    #         "page": body.get("page", 0),
    #         # "total_pages": body.get("total_pages", 0),
    #     }
    #
    # def get_product_info(self, category: str, sort_key, sort_value, page_size) -> dict:
    #     page_info = self.get_page_info(category, sort_key, sort_value, page_size)
    #     target_page = random.randrange(1, page_info.get("total_pages", 0))
    #
    #     response = self.product_api.products_by_category(
    #         category, sort_key, sort_value, target_page, page_size
    #     )
    #
    #     assert response.status_code == 200, \
    #         f"상품 조회 실패: status={response.status_code}"
    #
    #     body = response.json()
    #     assert isinstance(body, dict) and "items" in body, \
    #         "상품 목록에 items 키가 없습니다."
    #
    #     items = body.get("items", [])
    #     assert isinstance(items, list) and items, \
    #         "상품 목록이 리스트가 아니거나 비어 있습니다."
    #
    #     target_product = random.choice(items)
    #     return target_page, target_product


    # def get_random_items(self, category: str, sort_key, sort_value, page_size) -> dict:
    #     """지정한 카테고리의 첫 페이지에서 상품 하나를 랜덤 선택한다."""
    #     # page_info = self.get_page_info(category, sort_key, sort_value, page_size)
    #     # target_page = random.randrange(1, page_info.get("total_pages", 0))
    #
    #     response = self.product_api.products_by_category(
    #         category, sort_key, sort_value, 1, 20
    #     )
    #
    #     assert response.status_code == 200, \
    #         f"상품 조회 실패: status={response.status_code}"
    #
    #     body = response.json()
    #     assert isinstance(body, dict) and "items" in body, \
    #         "상품 목록에 items 키가 없습니다."
    #
    #     items = body.get("items", [])
    #     assert isinstance(items, list) and items, \
    #         "상품 목록이 리스트가 아니거나 비어 있습니다."
    #
    #     target_product = random.choice(items)
    #
    #     assert isinstance(target_product, dict), \
    #         "상품 정보가 딕셔너리가 아닙니다."
    #     assert "id" in target_product and "name" in target_product, \
    #         "상품 ID 또는 이름이 누락되었습니다."
    #
    #     return {
    #         "id": target_product.get("id", 0),
    #         "name": target_product.get("name", ""),
    #         # "page_info": target_page
    #     }





    #
    # def get_random_sold_out_item(self, category: str, sort_key, sort_value, page_size) -> dict:
    #     """페이지를 무작위 순서로 조회하여 품절 상품 하나를 반환한다."""
    #     page_info = self.get_page_info(category, sort_key, sort_value, page_size)
    #     assert isinstance(page_info, dict) and "total_pages" in page_info, \
    #         "전체 페이지 정보가 없습니다."
    #     total_pages = page_info.get("total_pages", 0)
    #     assert type(total_pages) is int and total_pages > 0, \
    #         f"전체 페이지 수가 올바르지 않습니다: {total_pages!r}"
    #
    #     target_pages = list(range(1, total_pages + 1))
    #     random.shuffle(target_pages)
    #
    #     for target_page in target_pages:
    #         response = self.product_api.products_by_category(
    #             category, sort_key, sort_value, target_page, page_size
    #         )
    #         assert response.status == 200, \
    #             f"상품 조회 실패: page={target_page}, status={response.status}"
    #
    #         body = response.json()
    #         assert isinstance(body, dict) and "items" in body, \
    #             "상품 목록에 items 키가 없습니다."
    #
    #         items = body.get("items", [])
    #         assert isinstance(items, list), "상품 목록이 리스트가 아닙니다."
    #
    #         for product in items:
    #             assert isinstance(product, dict), "상품 정보가 딕셔너리가 아닙니다."
    #             assert {"id", "name", "sold_out"}.issubset(product), \
    #                 "상품 ID, 이름 또는 품절 여부가 누락되었습니다."
    #             assert isinstance(product.get("sold_out", False), bool), \
    #                 "상품의 sold_out 값은 True 또는 False여야 합니다."
    #
    #         candidates = [
    #             product for product in items
    #             if product.get("sold_out", False) is True
    #         ]
    #         if not candidates:
    #             continue
    #
    #         target_product = random.choice(candidates)
    #         return target_page, target_product
    #         # return {
    #         #     "id": target_product.get("id", 0),
    #         #     "name": target_product.get("name", ""),
    #         #     "sold_out": target_product.get("sold_out", False),
    #         #     "page_info": target_page,
    #         # }
    #
    #     raise AssertionError(f"품절 상품이 없습니다: 카테고리={category}")






    # def get_sorted_products(self, category: str, sort_key: str, order: str) -> list:
    #     """지정한 정렬의 첫 페이지 상품을 조회하고 필수 정보를 검증한다."""
    #     response = self.product_api.products_by_category(
    #         category, sort_key, order, 1, 20,
    #     )
    #     context = f"카테고리={category}, 정렬={sort_key}:{order}"
    #     assert response.status == 200, \
    #         f"상품 정렬 API 호출 실패: {context}, status={response.status}"
    #
    #     body = response.json()
    #     assert isinstance(body, dict) and "items" in body, \
    #         f"상품 목록에 items 키가 없습니다: {context}"
    #     products = body.get("items", [])
    #     assert isinstance(products, list) and products, \
    #         f"정렬된 상품 목록이 리스트가 아니거나 비어 있습니다: {context}"
    #
    #     for product in products:
    #         assert isinstance(product, dict) and {"id", "category"}.issubset(product), \
    #             f"상품 ID 또는 카테고리가 누락되었습니다: {context}"
    #         product_id = product.get("id", 0)
    #         assert type(product_id) is int and product_id > 0, \
    #             f"상품 ID가 올바르지 않습니다: {context}, 상품코드={product_id!r}"
    #         assert product.get("category", "") == category, \
    #             f"선택한 카테고리와 다른 상품이 응답에 포함되었습니다: {context}"
    #
    #     return products









        # for category in categories:
        #     assert isinstance(category, dict) and "slug" in category, "카테고리 slug가 없습니다."
        #     slug = category.get("slug", "")
        #     assert isinstance(slug, str) and slug.strip(), "카테고리 slug가 올바르지 않습니다."
        #
        # return random.choice(categories).get("slug", "")


    # def category_get_items(self):
    #     1234
    #
    #
    #
    # def get_items(self, response) -> list:
    #     """
    #         응답 바디에서 상품 목록(items)을 꺼낸다.
    #         items 키가 없으면 AssertionError → 호출한 검증 함수가 False 를 돌려준다.
    #     """
    #     body = response.json()
    #     assert "items" in body, "응답 바디에 items 키가 없음"
    #
    #     return body.get("items", [])
    #
    #
    # def get_page_info(self, response) -> dict:
    #     """페이지 검증에 필요한 응답 필드, 자료형, 전체 페이지 수를 확인한다."""
    #     body = response.json()
    #     assert isinstance(body, dict), "상품 목록 응답이 딕셔너리가 아닙니다."
    #
    #     required_fields = ("items", "total", "page", "page_size", "total_pages")
    #     missing_fields = [field for field in required_fields if field not in body]
    #     assert not missing_fields, f"페이지 정보 필수 키 누락: {missing_fields}"
    #     assert isinstance(body.get("items", []), list), "items가 리스트가 아닙니다."
    #
    #     for field in ("total", "page", "page_size", "total_pages"):
    #         value = body.get(field, 0)
    #         assert type(value) is int, f"{field}가 정수가 아닙니다: {value!r}"
    #         minimum = 0 if field == "total" else 1
    #         assert value >= minimum, f"{field} 값이 올바르지 않습니다: {value}"
    #
    #     total = body.get("total", 0)
    #     page_size = body.get("page_size", 0)
    #     expected_pages = max(1, (total + page_size - 1) // page_size)
    #     assert body.get("total_pages", 0) == expected_pages, \
    #         f"전체 페이지 수 불일치: 기대={expected_pages}, 실제={body.get('total_pages', 0)}"
    #
    #     return body
    #
    # def get_total_pages(self, response) -> int:
    #     """검증된 API 응답에서 전체 페이지 수를 반환한다."""
    #     return self.get_page_info(response).get("total_pages", 0)
