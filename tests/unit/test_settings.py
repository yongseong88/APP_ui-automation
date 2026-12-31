"""잘못된 설정이 세션 생성 전에 거부되는지 확인한다."""

import pytest

from utilities.File_read import Filereadutil
from utilities.settings import AppSettings

pytestmark = pytest.mark.unit


@pytest.fixture
def appium_config(monkeypatch):
    """실제 설정 파일을 건드리지 않고 테스트별로 JSON 내용을 변경한다."""
    files = Filereadutil()
    data = files.read_file(files.read_filepath("config", "appium.json"))
    monkeypatch.setattr(Filereadutil, "read_file", lambda self, file_path: data)
    return data


def test_environment_overrides_json_without_changing_defaults():
    """환경변수와 boolean 문자열을 적용하되 이후 설정 로딩에 누출하지 않는다."""
    settings = AppSettings.load(environ={
        "APPIUM_UDID": "device-under-test",
        "APPIUM_SERVER_URL": "http://localhost:4725/wd/hub/",
        "APPIUM_NO_RESET": "false",
    })
    assert settings.capabilities.get("appium:udid", "") == "device-under-test"
    assert settings.capabilities.get("appium:noReset") is False
    assert settings.server_url == "http://localhost:4725/wd/hub"
    assert "appium:udid" not in AppSettings.load(environ={}).capabilities


@pytest.mark.parametrize("key", ["appium:appPackage", "appium:appActivity", "appium:automationName"])
def test_missing_capability_does_not_fall_back_to_empty_string(appium_config, key):
    """필수 capability가 없으면 빈 기본값으로 실행하지 않는다."""
    appium_config.get("capabilities", {}).pop(key)
    with pytest.raises(ValueError, match=key):
        AppSettings.load(environ={})


@pytest.mark.parametrize("value", [0, -1, "20", True, float("inf")])
def test_invalid_wait_timeout_is_rejected(appium_config, value):
    """대기 시간의 범위와 자료형 오류를 구분해 거부한다."""
    appium_config["wait_timeout"] = value
    with pytest.raises(ValueError, match="wait_timeout"):
        AppSettings.load(environ={})


@pytest.mark.parametrize("value", ["", "yes", "0"])
def test_ambiguous_reset_environment_is_rejected(value):
    """오타가 앱 초기화 옵션을 바꾸지 못하게 boolean 문자열을 검증한다."""
    with pytest.raises(ValueError, match="APPIUM_NO_RESET"):
        AppSettings.load(environ={"APPIUM_NO_RESET": value})


def test_device_url_cannot_contain_a_page_path():
    """앱 서버 설정에서 허용하지 않는 페이지 경로를 미리 거부한다."""
    with pytest.raises(ValueError, match="device_base_url"):
        AppSettings.load(environ={"APP_DEVICE_BASE_URL": "http://10.0.2.2:8000/login"})


def test_settings_load_from_another_working_directory(tmp_path, monkeypatch):
    """IDE의 작업 디렉토리가 달라도 프로젝트 기본 설정을 읽는다."""
    monkeypatch.chdir(tmp_path)
    settings = AppSettings.load(environ={})
    assert settings.capabilities.get("appium:appPackage", "") == "com.marketfresh.app.debug"
