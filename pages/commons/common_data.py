"""홈 테스트의 API 데이터 조회와 필수 스키마 검증."""
import math
import random
from utilities.File_read import Filereadutil
from utilities.api import ProductApi, SectionApi
from utilities.logger import get_logger


class Commondata():
    """화면 동작 없이 검색 기준이 될 상품 데이터를 제공한다."""
    logger = get_logger(__name__)

    def __init__(self, api_session, settings):
        """공통 HTTP 세션을 사용하는 상품 API 객체를 생성한다."""
        self.File_read_util = Filereadutil()
        self.product_api = ProductApi(api_session, settings.api_base_url)

        # self.section_api = SectionApi(api_session, settings.api_base_url)


    def get_product_name(self, category_name: str):
        product_status = self.product_api.products_by_category(category_name, "id", "asc", 1, 20)
        assert product_status.status_code == 200, \
            f"상품 목록 API 호출 실패: status={product_status.status_code}"

        product_json = product_status.json()
        assert isinstance(product_json, dict) and "total" in product_json, \
            "상품 목록 응답에 전체 상품 수가 없습니다."

        product_total = product_json.get("total", 0)
        assert type(product_total) is int and product_total > 0, \
            f"전체 상품 수가 올바르지 않거나 상품이 없습니다: 카테고리={category_name}, total={product_total!r}"


        total_pages = math.ceil(product_total / 20)

        target_page = random.randint(1, total_pages)

        if target_page != 1:
            response = self.product_api.products_by_category(
                category_name, "id", "asc", target_page, 20
            )
            assert response.status_code == 200, \
                f"상품 목록 API 호출 실패: page={target_page}, status={response.status_code}"

            product_json = response.json()

        assert isinstance(product_json, dict) and "items" in product_json, \
            f"상품 목록 응답에 items가 없습니다: page={target_page}"

        products = product_json.get("items", [])
        assert isinstance(products, list) and products, \
            f"선택할 상품 목록이 없거나 형식이 잘못되었습니다: page={target_page}"

        target_product = random.choice(products)
        assert isinstance(target_product, dict) and "name" in target_product, \
            "선택한 상품에 상품명이 없습니다."

        product_name = target_product.get("name", "")
        assert isinstance(product_name, str) and product_name.strip(), \
            f"검색할 상품명이 올바르지 않습니다: {product_name!r}"

        return product_name




    # def get_section(self, key: str) -> dict:
    #     """
    #         구좌 키로 해당 구좌 정보를 반환한다.
    #         예) get_section("deal") → {"key": "deal", "title": "...", "products": [...]}
    #     """
    #     status = 0
    #     try:
    #         response = self.section_api.section_info()
    #         status = response.status
    #         assert status == 200, f"구좌 API 호출 실패: status={status}"
    #         sections = response.json().get("items", [])
    #         target = next((sc for sc in sections if sc.get("key", "") == key), None)
    #
    #         if target is None:
    #             raise KeyError(f"'{key}' 구좌가 응답에 없습니다.")
    #
    #         return target
    #
    #     except Exception:
    #         self.logger.exception(
    #             "Homedata.get_section 실패: 구좌=%r, API status=%s",
    #             key, status,
    #         )
    #         raise














    def search_product(self) -> dict:
        """상품 응답 상태·필수 ID·상품명을 검증하고 검색 대상을 반환한다."""
        response = self.product_api.products()
        assert response.status_code == 200, f"상품 API 실패: status={response.status_code}"

        body = response.json()
        assert isinstance(body, dict) and "items" in body, "상품 응답에 items가 없습니다."

        items = body.get("items", [])
        assert isinstance(items, list) and items, "검색에 사용할 상품이 없습니다."

        product = items[0]
        assert isinstance(product, dict), "상품 항목은 객체여야 합니다."
        assert "id" in product and type(product.get("id")) is int, "상품 ID가 누락되었거나 잘못되었습니다."
        assert product.get("id", 0) > 0, "상품 ID는 양수여야 합니다."
        assert "name" in product and isinstance(product.get("name"), str), "상품명이 누락되었습니다."
        assert product.get("name", "").strip(), "상품명이 비어 있습니다."

        return product
