"""WebView 드라이버 연결 없이 확인할 수 있는 네이티브 테스트."""

import pytest

from pages.app.app_page import AppPage

pytestmark = [pytest.mark.native, pytest.mark.regression]


@pytest.mark.smoke
def test_app_shell_is_displayed(driver, app_settings):
    """앱 실행 시 제목과 네이티브 탐색 버튼이 표시된다."""
    app = AppPage(driver, app_settings)
    assert app.shell_is_displayed(), "앱 네이티브 탐색 영역 미노출"


@pytest.mark.sanity
def test_server_settings_open_and_cancel(driver, app_settings):
    """서버 설정을 열고 취소하면 앱 화면으로 복귀한다."""
    app = AppPage(driver, app_settings)
    app.open_settings()
    assert app.settings_is_displayed(), "서버 설정 입력란 미노출"
    app.cancel_settings()
    assert app.shell_is_displayed(), "설정 취소 후 앱 화면 미노출"
