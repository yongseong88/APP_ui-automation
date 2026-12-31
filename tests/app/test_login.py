"""로그인·오류·로그아웃을 Action 계층으로 실행한다."""

import pytest

from pages.login.login_action import LoginAction

pytestmark = [pytest.mark.webview, pytest.mark.ui_journey, pytest.mark.regression]


@pytest.mark.smoke
def test_login_success(driver, app_settings):
    """정상 계정으로 로그인하면 홈에 사용자명이 표시된다."""
    LoginAction(driver, app_settings).verify_success()


@pytest.mark.sanity
def test_login_failure(driver, app_settings):
    """잘못된 비밀번호로 로그인하면 오류 문구가 표시된다."""
    LoginAction(driver, app_settings).verify_failure()


def test_logout(driver, app_settings):
    """로그아웃하면 비회원 상태로 돌아온다."""
    LoginAction(driver, app_settings).verify_logout()
