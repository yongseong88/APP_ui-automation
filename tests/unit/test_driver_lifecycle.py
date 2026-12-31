"""세션 생성·테스트 실패·아티팩트 수집 실패 시 종료 보장을 검증한다."""

import subprocess
import sys
from unittest.mock import Mock

import pytest

from utilities.artifacts import save_failure_artifacts
from utilities.driver_factory import create_driver
from utilities.settings import AppSettings

pytestmark = pytest.mark.unit


def test_initialization_failure_closes_created_session(monkeypatch):
    """Remote 생성 뒤 초기 설정이 실패해도 드라이버를 종료한다."""
    driver = Mock()
    driver.implicitly_wait.side_effect = RuntimeError("initialization failure")
    monkeypatch.setattr("utilities.driver_factory.webdriver.Remote", Mock(return_value=driver))
    with pytest.raises(RuntimeError, match="initialization failure"):
        create_driver(AppSettings.load(environ={}))
    driver.quit.assert_called_once_with()


def test_screenshot_failure_does_not_prevent_source_capture(tmp_path):
    """스크린샷 오류가 발생해도 페이지 소스를 남기고 원래 테스트를 방해하지 않는다."""
    driver = Mock()
    driver.get_screenshot_as_png.side_effect = RuntimeError("screenshot failure")
    driver.page_source = "<hierarchy />"
    paths = save_failure_artifacts(driver, tmp_path, "tests/test_example.py::test_case", "call")
    assert len(paths) == 1
    assert paths[0].read_text(encoding="utf-8") == "<hierarchy />"


@pytest.mark.parametrize("failure", ["none", "call", "setup"])
def test_pytest_fixture_captures_before_quit_and_closes_once(tmp_path, failure, pytestconfig):
    """실제 pytest 수명주기에서 setup/call 실패를 수집한 후 세션을 한 번 종료한다."""
    original = (pytestconfig.rootpath / "conftest.py").read_text(encoding="utf-8")
    extra = '''
from pathlib import Path
from types import SimpleNamespace


def record(event):
    """수명주기 이벤트를 검증용 파일에 기록한다."""
    with Path(__file__).with_name("events.txt").open("a") as output:
        output.write(event + "\\n")


class FakeDriver:
    """외부 서버 없이 fixture 동작을 확인하는 드라이버."""

    def quit(self):
        """종료 시점을 기록한다."""
        record("quit")

    def get_screenshot_as_png(self):
        """스크린샷 요청 시점을 기록한다."""
        record("screenshot")
        return b"test-image"

    @property
    def page_source(self):
        """소스 요청 시점을 기록한다."""
        record("source")
        return "<hierarchy />"


def create_driver(settings):
    """Appium 연결 없이 대역을 생성한다."""
    record("create")
    return FakeDriver()


@pytest.fixture
def app_settings():
    """임시 디렉토리에 아티팩트를 저장하도록 설정한다."""
    return SimpleNamespace(artifacts_dir=Path(__file__).with_name("artifacts"))


@pytest.fixture
def broken_setup(driver):
    """세션 생성 이후 발생하는 fixture 오류를 재현한다."""
    raise RuntimeError("expected setup failure")
'''
    (tmp_path / "conftest.py").write_text(original + extra, encoding="utf-8")
    (tmp_path / "pytest.ini").write_text(f"[pytest]\npythonpath = {pytestconfig.rootpath}\n", encoding="utf-8")
    fixture_name = "broken_setup" if failure == "setup" else "driver"
    condition = "False" if failure == "call" else "True"
    (tmp_path / "test_example.py").write_text(
        f'def test_example({fixture_name}):\n    """의도한 테스트 결과를 만든다."""\n    assert {condition}\n',
        encoding="utf-8",
    )
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-c", str(tmp_path / "pytest.ini"), str(tmp_path)],
        cwd=tmp_path, capture_output=True, text=True, timeout=30,
    )
    assert result.returncode == (0 if failure == "none" else 1), result.stdout + result.stderr
    events = (tmp_path / "events.txt").read_text().splitlines()
    assert events == (["create", "quit"] if failure == "none" else ["create", "screenshot", "source", "quit"])
