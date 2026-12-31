"""주문 가능 상품 조회와 앱 정렬값을 기기 없이 검증한다."""

from unittest.mock import Mock, call

import pytest

from pages.category.category_action import Categoryaction
from pages.category.category_data import Categorydata
from pages.category.category_page import CategoryPage
from utilities.settings import AppSettings

pytestmark = pytest.mark.unit


@pytest.mark.parametrize("method, expected", [
    ("default_sort", "id:asc"),
    ("price_asc_sort", "price:asc"),
    ("price_desc_sort", "price:desc"),
    ("name_asc_sort", "name:asc"),
])
def test_category_sort_matches_api(method, expected):
    """화면에서 선택한 정렬과 상품 조회에 쓰는 정렬이 일치한다."""
    page = CategoryPage(Mock(), AppSettings.load(environ={}))
    page.element_dropdown = Mock()
    page.wait_hidden = Mock()

    sort_key, order = getattr(page, method)()

    page.element_dropdown.assert_called_once_with(page.category_locator.sort_dropdown, expected)
    assert f"{sort_key}:{order}" == expected


def test_orderable_product_uses_http_session():
    """상품 조회에 HTTP 세션을 사용하고 품절 상품은 선택하지 않는다."""
    driver, session = Mock(), Mock()
    settings = AppSettings.load(environ={})
    action = Categoryaction(driver, settings, session)
    response = session.get.return_value
    response.status_code = 200
    available = {"id": 2, "name": "양파", "sold_out": False}
    response.json.return_value = {
        "total_pages": 1, "page_size": 20,
        "items": [{"id": 1, "name": "당근", "sold_out": True}, available],
    }

    page, item = action.category_data.get_random_orderable_item("vegetables", "id", "asc")

    assert (page, item) == (1, available)
    driver.get.assert_not_called()
    session.get.assert_called_with(
        f"{settings.api_base_url}/api/products",
        params={"category": "vegetables", "sort": "id", "order": "asc", "page": 1, "page_size": 20},
    )


def test_page_info_checks_status_before_json():
    """목록 API 오류를 JSON 변환이나 예외 로그가 가리지 않는다."""
    session = Mock()
    session.get.return_value.status_code = 503
    action = Categoryaction(Mock(), AppSettings.load(environ={}), session)
    action.switch_to_webview = Mock()
    action.wait_hidden = Mock()
    with pytest.raises(AssertionError, match="status=503"):
        action.category_orderable_product_select("vegetables", "id", "asc")
    session.get.return_value.json.assert_not_called()


def test_missing_product_fields_fail_before_selection():
    """필수 품절 여부가 누락되면 상품 선택 단계에서 실패한다."""
    session = Mock()
    response = session.get.return_value
    response.status_code = 200
    response.json.return_value = {
        "total_pages": 1, "page_size": 20, "items": [{"id": 1, "name": "양파"}],
    }
    data = Categorydata(session, AppSettings.load(environ={}))
    with pytest.raises(AssertionError, match="품절 여부"):
        data.get_random_orderable_item("vegetables", "id", "asc")


def test_scroll_stops_when_target_is_loaded():
    """상품이 이미 추가됐으면 다음 묶음을 요청하지 않고 해당 카드로 이동한다."""
    page = CategoryPage(Mock(), AppSettings.load(environ={}))
    page.is_displayed = Mock(side_effect=[False, True])
    page.get_element_attribute = Mock(side_effect=["20", "40"])
    page.scroll_to_element = Mock()

    page.scroll_to_product(35, 3)

    assert page.scroll_to_element.call_args_list == [
        call(page.category_locator.category_sentinel),
        call(page.common_locator.product_card(35)),
    ]
