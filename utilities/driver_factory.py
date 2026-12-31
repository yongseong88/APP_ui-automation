"""Appium의 options API로 Android 세션을 생성한다."""
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.webdriver import WebDriver

from utilities.logger import get_logger
from utilities.settings import AppSettings

logger = get_logger(__name__)


def create_driver(settings: AppSettings) -> WebDriver:
    """ChromeDriver 캐시를 준비하고 UiAutomator2 세션의 implicit wait를 끈다."""
    options = UiAutomator2Options().load_capabilities(settings.capabilities)
    if not (
        settings.capabilities.get("appium:chromedriverExecutable", "")
        or settings.capabilities.get("appium:chromedriverExecutableDir", "")
    ):
        chromedriver_dir = (settings.artifacts_dir / "chromedriver").resolve()
        chromedriver_dir.mkdir(parents=True, exist_ok=True)
        options.set_capability("appium:chromedriverExecutableDir", str(chromedriver_dir))
        logger.info("ChromeDriver 자동 다운로드·검색 경로: %s", chromedriver_dir)

    driver = webdriver.Remote(command_executor=settings.server_url, options=options)

    try:
        driver.implicitly_wait(0)

    except Exception:
        try:
            driver.quit()
        except Exception:
            logger.exception("초기 설정 실패 후 Appium 세션 종료 실패")
        raise
    return driver
