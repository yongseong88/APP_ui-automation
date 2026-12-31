"""Appium 세션과 분리한 읽기 전용 백엔드 API 호출."""

import requests
from urllib.parse import quote




class SectionApi:
    def __init__(self, session: requests.Session, base_url: str, timeout: float = 10):
        self.session = session
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def section_info(self):
        """구좌(홈 큐레이션 섹션) 목록 조회 API 호출 (GET /api/sections)."""
        return self.session.get(f"{self.base_url}/api/sections")


class ProductApi:
    """requests.Session을 주입받아 상품 API 연결을 재사용한다."""

    def __init__(self, session: requests.Session, base_url: str, timeout: float = 10):
        """호스트에서 접근하는 백엔드 주소와 요청 제한 시간을 저장한다."""
        self.session = session
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout


    def search_query(self, text: str) :

        param_info = {
            "page_size": 50,
            "q": text
        }

        return self.session.get(f"{self.base_url}/api/products/", params=param_info)


    def product_detail(self, product_id: int):
        """상품 상세 조회 API 호출 (GET /api/products/{product_id})."""
        return self.session.get(f"{self.base_url}/api/products/{product_id}")


    def products(self) -> requests.Response:
        """검색 시나리오에 사용할 첫 번째 상품 목록을 요청한다."""
        return self.session.get(
            f"{self.base_url}/api/products",
            params={"page": 1, "page_size": 1, "delay_ms": 0},
            timeout=self.timeout,
        )

    def products_by_category(self, category: str, sort: str, order: str, page: int, page_size: int):
        """카테고리 필터 + 정렬 조건으로 상품 목록 조회 (GET /api/products)."""
        param_info = {
            "category": category,
            "sort": sort,
            "order": order,
            "page": page,
            "page_size": page_size,
        }

        return self.session.get(f"{self.base_url}/api/products", params=param_info)

