"""Appium·HTTP 세션의 생성/종료와 실패 증거 수집을 담당한다."""
import time

import allure
import pytest
import requests
from appium.webdriver.appium_service import AppiumService
from urllib.parse import urlsplit
from utilities.artifacts import save_failure_artifacts
from utilities.driver_factory import create_driver
from utilities.logger import get_logger
from utilities.settings import AppSettings
import subprocess

logger = get_logger(__name__)
DRIVER_KEY = pytest.StashKey()
SETTINGS_KEY = pytest.StashKey()


@pytest.fixture(scope="session")
def app_settings():
    """드라이버가 필요한 시점에 실행 설정을 읽고 검증한다."""
    return AppSettings.load()


@pytest.fixture(scope="session")
def appium_server(app_settings):
    """테스트 세션에서 사용할 로컬 Appium 서버를 시작하고 종료한다."""
    service = AppiumService()
    server_url = app_settings.server_url

    try:
        parsed = urlsplit(server_url)

        # 이 fixture는 현재 컴퓨터에서 HTTP 서버를 실행한다.
        if parsed.scheme != "http" or parsed.hostname not in (
            "127.0.0.1",
            "localhost",
        ):
            raise ValueError(
                f"로컬 HTTP Appium 서버 주소가 필요합니다: {server_url}"
            )

        if parsed.port is None:
            raise ValueError(
                f"Appium 서버 주소에 포트를 지정해 주세요: {server_url}"
            )

        logger.info("Appium 서버 시작 중: url=%s", server_url)

        process = service.start(
            args=[
                "--address", parsed.hostname,
                "--port", str(parsed.port),
                "--base-path", parsed.path or "/",
                "--allow-insecure", "uiautomator2:chromedriver_autodownload",
            ],
            timeout_ms=30000,
            # 읽지 않는 PIPE에 로그가 쌓이지 않도록 콘솔로 출력한다.
            stdout=None,
            stderr=None,
        )

        if not service.is_running or not service.is_listening:
            raise RuntimeError(
                f"Appium 서버가 요청을 받을 준비가 되지 않았습니다: {server_url}"
            )

        logger.info("Appium 서버 시작 완료: url=%s", server_url)

        yield {
            "url": server_url,
            "process": process,
        }

    except Exception:
        logger.exception("Appium 서버 실행 실패: url=%s", server_url)
        raise

    finally:
        # 이 service가 시작한 서버를 종료한다.
        if service.stop():
            logger.info("Appium 서버 종료 완료: url=%s", server_url)



@pytest.fixture
def initialize_driver(request, app_settings, appium_server):
    """Appium 서버 준비 후 드라이버를 생성하고 테스트 종료 시 정리한다."""
    instance = create_driver(app_settings)

    request.node.stash[DRIVER_KEY] = instance
    request.node.stash[SETTINGS_KEY] = app_settings

    try:
        request.cls.driver = instance
        request.cls.app_settings = app_settings

        yield instance

    finally:
        try:
            instance.quit()
        finally:
            del request.node.stash[DRIVER_KEY]
            del request.node.stash[SETTINGS_KEY]


@pytest.fixture
def api_session():
    """API 조회용 HTTP 세션을 재사용하고 테스트 종료 시 정리한다."""
    with requests.Session() as session:
        yield session


# @pytest.hookimpl(hookwrapper=True)
# def pytest_runtest_makereport(item, call):
#     """setup/call 실패를 세션 종료 전에 저장하고 Allure에도 첨부한다."""
#     outcome = yield
#     report = outcome.get_result()
#     instance = item.stash.get(DRIVER_KEY, None)
#     settings = item.stash.get(SETTINGS_KEY, None)
#     if report.failed and instance is not None and settings is not None:
#         paths = save_failure_artifacts(instance, settings.artifacts_dir, item.nodeid, report.when)
#         for path in paths:
#             try:
#                 kind = allure.attachment_type.PNG if path.suffix == ".png" else allure.attachment_type.TEXT
#                 allure.attach.file(str(path), name=path.name, attachment_type=kind)
#             except Exception:
#                 logger.exception("Allure 실패 아티팩트 첨부 실패")
#         if paths:
#             report.sections.append(("실패 아티팩트", "\n".join(map(str, paths))))
