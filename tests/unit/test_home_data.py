"""API의 누락된 필수 데이터가 UI 비교에 사용되지 않도록 검증한다."""

from unittest.mock import Mock

import pytest

from pages.home.home_data import HomeData
from utilities.settings import AppSettings

pytestmark = pytest.mark.unit


@pytest.mark.parametrize("body", [
    {}, {"items": []}, {"items": [{"name": "상품"}]},
    {"items": [{"id": True, "name": "상품"}]}, {"items": [{"id": 1, "name": ""}]},
])
def test_invalid_product_schema_is_rejected(body):
    """누락된 items·상품 ID·상품명이 기본값으로 통과하지 않는다."""
    session = Mock()
    session.get.return_value.status_code = 200
    session.get.return_value.json.return_value = body
    with pytest.raises(AssertionError):
        HomeData(session, AppSettings.load(environ={})).search_product()


def test_http_failure_is_checked_before_reading_json():
    """오류 HTTP 응답을 정상 상품으로 처리하지 않는다."""
    session = Mock()
    session.get.return_value.status_code = 503
    with pytest.raises(AssertionError, match="status=503"):
        HomeData(session, AppSettings.load(environ={})).search_product()
    session.get.return_value.json.assert_not_called()
