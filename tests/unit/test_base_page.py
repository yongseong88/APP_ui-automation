"""대기 및 컨텍스트 처리에서 실제 오류를 숨기지 않는지 검증한다."""

from dataclasses import replace
from itertools import chain, repeat
from unittest.mock import Mock

import pytest
from selenium.common.exceptions import (
    InvalidSessionIdException,
    NoSuchElementException,
    StaleElementReferenceException,
    TimeoutException,
)
from selenium.webdriver.remote.webelement import WebElement

from pages.base_page import BasePage
from utilities.settings import AppSettings

pytestmark = pytest.mark.unit


def make_page():
    """기기를 연결하지 않는 드라이버 대역과 짧은 대기 설정을 만든다."""
    driver = Mock()
    settings = replace(AppSettings.load(environ={}), wait_timeout=0.01, context_timeout=0.01)
    return BasePage(driver, settings), driver


def test_visible_wait_relocates_stale_elements():
    """재렌더링으로 stale 요소가 생기면 새 요소를 찾아 검증한다."""
    page, driver = make_page()
    stale, fresh = Mock(spec=WebElement), Mock(spec=WebElement)
    stale.is_displayed.side_effect = StaleElementReferenceException()
    fresh.is_displayed.return_value = True
    driver.find_element.side_effect = [stale, fresh]
    assert page.wait_visible(("id", "example"), timeout=1) is fresh


def test_missing_element_returns_false_but_broken_session_propagates():
    """요소 미노출은 False로 처리하고 세션 장애는 예외로 전달한다."""
    page, driver = make_page()
    driver.find_element.side_effect = NoSuchElementException("element not found")
    assert page.is_displayed(("id", "missing"), timeout=0) is False
    driver.find_element.side_effect = InvalidSessionIdException("session closed")
    with pytest.raises(InvalidSessionIdException):
        page.is_displayed(("id", "missing"), timeout=0)


def test_text_check_requires_visible_element():
    """숨은 요소의 빈 텍스트가 검증을 통과하지 않는다."""
    page, driver = make_page()
    element = Mock(spec=WebElement)
    element.is_displayed.return_value = False
    element.text = ""
    driver.find_element.return_value = element
    assert page.check_text(("id", "message"), "", timeout=0) is False


def test_click_waits_until_visible_button_is_enabled():
    """보이는 버튼이 비활성 상태라면 활성화된 후 한 번만 클릭한다."""
    page, driver = make_page()
    button = Mock(spec=WebElement)
    button.is_displayed.return_value = True
    button.is_enabled.side_effect = [False, True]
    driver.find_element.return_value = button

    page.element_by_click(("id", "submit"))

    button.click.assert_called_once_with()
    assert button.is_enabled.call_count == 2


def test_hidden_button_fails_without_clicking():
    """버튼이 끝까지 보이지 않으면 클릭을 생략한 채 성공 처리하지 않는다."""
    page, driver = make_page()
    button = Mock(spec=WebElement)
    button.is_displayed.return_value = False
    driver.find_element.return_value = button

    with pytest.raises(TimeoutException, match="클릭 불가"):
        page.element_by_click(("id", "submit"))

    button.click.assert_not_called()


def test_click_relocates_replaced_button():
    """클릭 대기 중 교체된 버튼을 같은 locator로 다시 찾아 클릭한다."""
    page, driver = make_page()
    old, fresh = Mock(spec=WebElement), Mock(spec=WebElement)
    old.is_displayed.return_value = True
    old.is_enabled.side_effect = StaleElementReferenceException()
    fresh.is_displayed.return_value = True
    fresh.is_enabled.return_value = True
    driver.find_element.side_effect = chain([old], repeat(fresh))

    page.element_by_click(("id", "button"))

    old.click.assert_not_called()
    fresh.click.assert_called_once_with()


def test_click_accepts_existing_web_element():
    """이미 찾은 WebElement도 표시·활성 상태를 확인하고 클릭한다."""
    page, driver = make_page()
    element = Mock(spec=WebElement)
    element.is_displayed.return_value = True
    element.is_enabled.return_value = True

    page.element_by_click(element)

    element.click.assert_called_once_with()
    driver.find_element.assert_not_called()
    driver.find_elements.assert_not_called()


def test_get_element_waits_for_locator_to_appear():
    """locator에 해당하는 요소가 늦게 나타나면 기다린 뒤 반환한다."""
    page, driver = make_page()
    element = Mock(spec=WebElement)
    driver.find_element.side_effect = [NoSuchElementException(), element]

    assert page.get_element_by_locator(("id", "button")) is element


def test_text_check_requires_exact_match():
    """기대 문구를 포함하기만 하는 더 긴 텍스트는 일치로 처리하지 않는다."""
    page, driver = make_page()
    element = Mock(spec=WebElement)
    element.is_displayed.return_value = True
    element.text = "로그인 실패"
    driver.find_element.return_value = element

    assert page.check_text(("id", "message"), "로그인", timeout=0) is False


def test_text_check_does_not_mix_visible_and_hidden_elements():
    """재렌더링 전 요소의 노출과 재렌더링 후 숨은 요소의 텍스트를 섞지 않는다."""
    page, driver = make_page()
    visible, hidden = Mock(spec=WebElement), Mock(spec=WebElement)
    visible.is_displayed.return_value = True
    visible.text = "처리 중"
    hidden.is_displayed.return_value = False
    hidden.text = ""
    driver.find_element.side_effect = chain([visible], repeat(hidden))

    assert page.check_text(("id", "message"), "", timeout=0) is False


def test_webview_selection_uses_target_app_package():
    """다른 앱의 WebView가 먼저 있어도 대상 앱의 컨텍스트만 선택한다."""
    page, driver = make_page()
    target = "WEBVIEW_com.marketfresh.app.debug"
    driver.contexts = ["NATIVE_APP", "WEBVIEW_another.app", target]
    driver.current_context = "NATIVE_APP"
    assert page.switch_to_webview() == target
    driver.switch_to.context.assert_called_once_with(target)


def test_keyboard_error_restores_original_context():
    """키보드 조작이 실패해도 이전 WebView 컨텍스트로 돌아간다."""
    page, driver = make_page()
    target = "WEBVIEW_com.marketfresh.app.debug"
    driver.current_context = target
    driver.is_keyboard_shown.return_value = True
    driver.hide_keyboard.side_effect = RuntimeError("keyboard failure")
    with pytest.raises(RuntimeError, match="keyboard failure"):
        page.hide_keyboard()
    assert driver.switch_to.context.call_args_list[0].args == ("NATIVE_APP",)
    assert driver.switch_to.context.call_args_list[1].args == (target,)
