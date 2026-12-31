"""Appium 네이티브·WebView 공통 조작. 모든 대기 시간은 초 단위다."""

from __future__ import annotations

from urllib.parse import urlsplit

from appium.webdriver.webdriver import WebDriver
from selenium.common.exceptions import (
    NoSuchElementException,
    StaleElementReferenceException,
    TimeoutException,
)
from selenium.webdriver import ActionChains
from selenium.webdriver.common.actions.action_builder import ActionBuilder
from selenium.webdriver.common.actions.pointer_input import PointerInput
from selenium.webdriver.common.actions import interaction
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait, Select



from utilities.settings import AppSettings

Locator = tuple[str, str]


class BasePage:
    """선택자는 locators에서 받고 재사용 가능한 사용자 동작만 제공한다."""

    def __init__(self, driver: WebDriver, settings: AppSettings):
        """드라이버와 실행 설정을 페이지 객체에 주입한다."""
        self.driver = driver
        self.settings = settings

    def get_element_by_locator(self, locator: Locator | WebElement) -> WebElement:
        """요소가 존재할 때까지 기다린 뒤 반환한다."""
        if isinstance(locator, WebElement):
            return locator

        return WebDriverWait(
            self.driver,
            timeout=self.settings.wait_timeout,
            poll_frequency=0.2,
            ignored_exceptions=(NoSuchElementException, StaleElementReferenceException),
        ).until(EC.presence_of_element_located(locator))

    def wait_visible(self, locator: Locator | WebElement, timeout=None) -> WebElement:
        """지정한 요소가 화면에 표시될 때까지 명시적으로 기다린다."""
        condition = EC.visibility_of(locator) if isinstance(locator, WebElement) else EC.visibility_of_element_located(locator)

        return WebDriverWait(
            self.driver,
            timeout=self.settings.wait_timeout if timeout is None else timeout,
            poll_frequency=0.2,
            ignored_exceptions=(NoSuchElementException, StaleElementReferenceException),
        ).until(condition, message=f"요소 미노출: {locator}")

    def is_displayed(self, locator: Locator | WebElement, timeout=None) -> bool:
        """대기 후 노출 여부를 반환하며 드라이버 오류는 숨기지 않는다."""
        try:
            self.wait_visible(locator, timeout)
            return True

        except TimeoutException:
            return False

    def wait_hidden(self, locator: Locator, timeout=None) -> None:
        """일치하는 모든 요소가 없어지거나 숨겨질 때까지 기다린다."""
        WebDriverWait(
            self.driver,
            timeout=self.settings.wait_timeout if timeout is None else timeout,
            poll_frequency=0.2,
            ignored_exceptions=(NoSuchElementException, StaleElementReferenceException),
        ).until(
            lambda driver: all(not item.is_displayed() for item in driver.find_elements(*locator)),
            message=f"요소가 계속 표시됨: {locator}",
        )

    def is_fully_in_viewport(self, locator: Locator | WebElement) -> bool:
        """스크롤하지 않고 WebView 화면 안에 요소 전체가 보이는지 즉시 확인한다."""
        try:
            element = self.wait_visible(locator, timeout=0)
            return self.driver.execute_script(
                """
                const element = arguments[0];
                const rect = element.getBoundingClientRect();
                const view = window.visualViewport;
                const left = view?.offsetLeft ?? 0;
                const top = view?.offsetTop ?? 0;
                const right = left + (view?.width ?? window.innerWidth);
                const bottom = top + (view?.height ?? window.innerHeight);
                if (rect.width <= 0 || rect.height <= 0 ||
                    rect.left < left || rect.right > right ||
                    rect.top < top || rect.bottom > bottom) return false;

                // 고정 헤더 등에 가려진 경우도 제외한다.
                const x = rect.left + rect.width / 2;
                const inset = Math.min(0.5, rect.height / 2);
                return [rect.top + inset, rect.top + rect.height / 2, rect.bottom - inset]
                    .every(y => element.contains(document.elementFromPoint(x, y)));
                """,
                element,
            )
        except (TimeoutException, StaleElementReferenceException):
            # 목록이 다시 그려져 방금 찾은 요소가 사라졌다.
            return False

    # def screen_y_range(self, root_locator, header_locator) -> tuple[float, float]:
    #     """현재 화면에서 고정 헤더를 제외한 세로 좌표 범위를 반환한다."""
    #
    #     root = self.get_element_by_locator(root_locator)
    #     header = self.get_element_by_locator(header_locator)
    #
    #     # 현재 세로 스크롤 위치
    #     scroll_top = root.get_property("scrollTop")
    #
    #     # 현재 WebView의 화면 높이
    #     screen_height = root.get_property("clientHeight")
    #
    #     # 상단 고정 헤더 높이
    #     header_height = header.get_property("offsetHeight")
    #
    #     if scroll_top is None or not screen_height or header_height is None:
    #         raise ValueError("WebView의 세로 범위를 확인할 수 없습니다.")
    #
    #     screen_start = scroll_top + header_height
    #     screen_end = scroll_top + screen_height
    #
    #     return screen_start, screen_end


    def within_bounds(self, root_locator, header_locator, card_locator, grid_locator, size="width") -> bool:
        """상품 카드가 지정된 영역 안에 완전히 노출되는지 확인한다."""
        try:
            if size not in ("width", "height"):
                raise ValueError(f"잘못된 크기 기준: {size}")

            position = "x" if size == "width" else "y"

            grid = self.wait_visible(grid_locator, timeout=0)
            card = self.wait_visible(card_locator, timeout=0)

            # 좌표 정보 추출
            grid_element = grid.rect
            card_element = card.rect

            # 좌표 및 크기 유효성 검사
            for rect in (grid_element, card_element):
                if position not in rect or size not in rect:
                    raise ValueError(f"좌표 정보 누락: {rect}")

                if rect.get(size, 0) <= 0:
                    return False

            # 그리드 시작점과 끝점
            grid_start = grid_element.get(position, 0)
            grid_end = grid_start + grid_element.get(size, 0)

            # 상품 카드 시작점과 끝점
            card_start = card_element.get(position, 0)
            card_end = card_start + card_element.get(size, 0)

            # 기존 그리드 좌표의 반올림 오차를 1px까지 허용
            visible_start = grid_start - 1
            visible_end = grid_end + 1

            # 카테고리의 세로 좌표를 확인하는 경우
            if size == "height":
                root = self.get_element_by_locator(root_locator)
                header = self.get_element_by_locator(header_locator)

                # 현재 세로 스크롤 위치
                scroll_top = root.get_property("scrollTop")

                # 현재 WebView의 화면 높이
                screen_height = root.get_property("clientHeight")

                # 상단 고정 헤더 높이
                header_height = header.get_property("offsetHeight")

                if scroll_top is None or not screen_height or header_height is None:
                    raise ValueError("WebView의 세로 범위를 확인할 수 없습니다.")

                screen_start = scroll_top + header_height
                screen_end = scroll_top + screen_height

                visible_start = max(visible_start, screen_start)
                visible_end = min(visible_end, screen_end)

            return (
                    card_start >= visible_start
                    and card_end <= visible_end
            )


        except (
            NoSuchElementException,
            TimeoutException,
            StaleElementReferenceException,
        ):
            return False






        if size == "width":
            position = "x"
        elif size == "height":
            position = "y"
        else:
            raise ValueError(f"잘못된 크기 기준: {size}")

        for rect in (grid_element, card_element):
            if position not in rect or size not in rect:
                raise ValueError(f"좌표 정보 누락: {rect}")

            if rect.get(size, 0) <= 0:
                raise ValueError(f"잘못된 요소 크기: {rect}")

        grid_start = grid_element.get(position, 0)
        grid_end = grid_start + grid_element.get(size, 0)

        card_start = card_element.get(position, 0)
        card_end = card_start + card_element.get(size, 0)

        return (
            card_start >= grid_start - 1
            and card_end <= grid_end + 1
        )

    def element_by_click(self, locator: Locator | WebElement) -> None:
        """요소가 보이고 활성화될 때까지 기다린 뒤 클릭한다."""
        WebDriverWait(
            self.driver,
            timeout=self.settings.wait_timeout,
            poll_frequency=0.2,
            ignored_exceptions=(NoSuchElementException, StaleElementReferenceException),
        ).until(EC.element_to_be_clickable(locator), message=f"클릭 불가: {locator}").click()

    def scroll_to_element(self, locator):
        element = self.get_element_by_locator(locator)

        self.driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center', inline: 'center'});",
            element
        )

    def screen_drag(self, height_start: float, height_end: float) -> None:

        # 화면 크기 가져오기 (한 번만)
        size = self.driver.get_window_size()
        start_x = size.get('width', 0) // 2
        start_y = int(size.get("height", 0) * height_start)
        # start_y = int(size.get("height", 0) * 0.8)
        end_y = int(size.get("height", 0) * height_end)
        # end_y = int(size.get("height", 0) * 0.5)

        actions = ActionChains(self.driver)
        actions.w3c_actions = ActionBuilder(self.driver, mouse=PointerInput(interaction.POINTER_TOUCH, "touch"))

        actions.w3c_actions.pointer_action.move_to_location(start_x, start_y)
        actions.w3c_actions.pointer_action.pointer_down()
        actions.w3c_actions.pointer_action.move_to_location(start_x, end_y)
        actions.w3c_actions.pointer_action.release()
        actions.perform()

    def element_dropdown(self, locator: Locator, value: str) -> None:
        """드롭다운의 value에 해당하는 옵션을 선택한다."""
        dropdown = self.wait_visible(locator)

        assert dropdown.is_enabled(), \
            f"드롭다운이 비활성화되어 있습니다: {locator}"

        select = Select(dropdown)
        select.select_by_value(value)

        selected_value = select.first_selected_option.get_attribute("value")

        assert selected_value == value, \
            f"드롭다운 선택 불일치: 기대={value}, 실제={selected_value}"



    def input_text(self, locator: Locator, text: str) -> None:
        """입력란을 비우고 값을 입력하며 입력값은 로그에 기록하지 않는다."""
        element = WebDriverWait(
            self.driver,
            timeout=self.settings.wait_timeout,
            poll_frequency=0.2,
            ignored_exceptions=(NoSuchElementException, StaleElementReferenceException),
        ).until(EC.element_to_be_clickable(locator))
        element.clear()
        element.send_keys(text)

    def press_key(self, locator: Locator, key: str) -> None:
        """WebView 요소에 Enter 등 키 입력을 전달한다."""
        WebDriverWait(
            self.driver,
            timeout=self.settings.wait_timeout,
            poll_frequency=0.2,
            ignored_exceptions=(NoSuchElementException, StaleElementReferenceException),
        ).until(EC.element_to_be_clickable(locator)).send_keys(key)

    def element_by_msg(self, locator: Locator | WebElement) -> str:
        """화면에 보이는 요소의 텍스트를 반환한다."""
        element = self.wait_visible(locator)
        return element.text

    def get_element_attribute(self, locator: Locator | WebElement, name: str):
        """요소의 속성을 공통 경로에서 조회한다."""
        element = self.get_element_by_locator(locator)
        return element.get_attribute(name)

    def check_text(self, locator: Locator, expected: str, timeout=None) -> bool:
        """요소가 표시되고 전체 텍스트가 기대값과 일치할 때까지 기다린다."""
        try:
            WebDriverWait(
                self.driver,
                timeout=self.settings.wait_timeout if timeout is None else timeout,
                poll_frequency=0.2,
                ignored_exceptions=(NoSuchElementException, StaleElementReferenceException),
            ).until(lambda driver: any(
                element.is_displayed() and element.text == expected
                for element in (driver.find_element(*locator),)
            ))
            return True
        except TimeoutException:
            return False

    def check_path(self, expected: str) -> bool:
        """WebView의 URL 경로가 기대한 화면 경로로 바뀌는지 확인한다."""
        try:
            WebDriverWait(
                self.driver,
                timeout=self.settings.wait_timeout,
                poll_frequency=0.2,
                ignored_exceptions=(NoSuchElementException, StaleElementReferenceException),
            ).until(lambda driver: urlsplit(driver.current_url).path == expected)
            return True
        except TimeoutException:
            return False

    def switch_to_native(self) -> None:
        """네이티브 UI 동작 전에 NATIVE_APP 컨텍스트로 전환한다."""
        if self.driver.current_context != "NATIVE_APP":
            self.driver.switch_to.context("NATIVE_APP")

    def switch_to_webview(self) -> str:
        """대상 앱 패키지의 WebView를 기다리고 다른 앱 컨텍스트는 선택하지 않는다."""
        package = self.settings.capabilities.get("appium:appPackage", "")
        context = f"WEBVIEW_{package}"
        WebDriverWait(
            self.driver,
            timeout=self.settings.context_timeout,
            poll_frequency=0.2,
            ignored_exceptions=(NoSuchElementException, StaleElementReferenceException),
        ).until(
            lambda driver: context in driver.contexts,
            message=f"WebView 없음: {context}. 디버그 APK와 WebView 디버깅 설정을 확인하세요.",
        )
        if self.driver.current_context != context:
            self.driver.switch_to.context(context)
        return context

    def hide_keyboard(self) -> None:
        """네이티브 컨텍스트에서 표시된 키보드만 숨기고 이전 컨텍스트로 복귀한다."""
        previous = self.driver.current_context
        self.switch_to_native()
        try:
            if self.driver.is_keyboard_shown():
                self.driver.hide_keyboard()
        finally:
            if previous != "NATIVE_APP":
                self.driver.switch_to.context(previous)

    def swipe_up(self, duration_ms: int = 600) -> None:
        """현재 화면 크기를 기준으로 위쪽 터치 스와이프를 수행한다."""
        previous = self.driver.current_context
        self.switch_to_native()
        try:
            size = self.driver.get_window_size()
            for key in ("width", "height"):
                if key not in size or type(size.get(key)) is not int or size.get(key, 0) <= 0:
                    raise ValueError(f"화면 크기 응답 오류: {key}")
            width, height = size.get("width", 0), size.get("height", 0)
            self.driver.swipe(
                width // 2, int(height * 0.75), width // 2, int(height * 0.3), duration_ms
            )
        finally:
            if previous != "NATIVE_APP":
                self.driver.switch_to.context(previous)
