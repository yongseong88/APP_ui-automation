"""JSON 기본 설정과 환경변수를 합쳐 Appium 실행 설정을 검증한다."""

from __future__ import annotations

import math
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping
from urllib.parse import urlsplit

from utilities.File_read import Filereadutil


def required_text(data: Mapping, key: str) -> str:
    """필수 키가 존재하고 비어 있지 않은 문자열인지 검증한다."""
    if key not in data:
        raise ValueError(f"필수 설정이 없습니다: {key}")
    value = data.get(key, "")
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"비어 있지 않은 문자열이 필요합니다: {key}")
    return value.strip()


def validate_url(value: str, name: str, origin_only: bool = False) -> str:
    """서버 URL 형식과 앱 서버의 origin 제약을 검증한다."""
    parsed = urlsplit(value)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise ValueError(f"{name}에는 http(s) URL이 필요합니다.")

    if parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValueError(f"{name}에는 계정 정보·쿼리·프래그먼트를 넣지 마세요.")

    if origin_only and parsed.path not in ("", "/"):
        raise ValueError(f"{name}에는 서버 주소만 지정하세요.")
    parsed.port  # 잘못된 포트도 세션 생성 전에 검증한다.
    return value.rstrip("/")


@dataclass(frozen=True)
class AppSettings:
    """테스트와 페이지 객체에 주입하는 실행 설정."""

    server_url: str
    api_base_url: str
    device_base_url: str
    wait_timeout: float
    context_timeout: float
    artifacts_dir: Path
    capabilities: dict

    @classmethod
    def load(cls, *, environ: Mapping[str, str] | None = None) -> AppSettings:
        """config/appium.json을 읽고 환경변수와 필수 capability를 검증한다."""
        env = os.environ if environ is None else environ

        files = Filereadutil()
        path = files.read_filepath("config/appium.json")
        data = files.read_file(path)

        if not isinstance(data, dict):
            raise ValueError(f"Appium 설정 파일을 JSON 객체로 읽을 수 없습니다: {path}")

        if "capabilities" not in data or not isinstance(data.get("capabilities", {}), dict):
            raise ValueError("capabilities 객체가 필요합니다.")

        caps = dict(data.get("capabilities", {}))
        capability_env = {
            "APPIUM_UDID": "appium:udid",
            "APPIUM_DEVICE_NAME": "appium:deviceName",
            "APPIUM_PLATFORM_VERSION": "appium:platformVersion",
            "APPIUM_APP": "appium:app",
            "APPIUM_APP_PACKAGE": "appium:appPackage",
            "APPIUM_APP_ACTIVITY": "appium:appActivity",
            "APPIUM_CHROMEDRIVER_EXECUTABLE": "appium:chromedriverExecutable",
        }

        for env_key, cap_key in capability_env.items():
            if env_key in env:
                caps[cap_key] = required_text(env, env_key)

        if "APPIUM_NO_RESET" in env:
            no_reset = required_text(env, "APPIUM_NO_RESET").lower()
            if no_reset not in ("true", "false"):
                raise ValueError("APPIUM_NO_RESET은 true 또는 false여야 합니다.")
            caps["appium:noReset"] = no_reset == "true"

        if required_text(caps, "platformName").lower() != "android":
            raise ValueError("MarketFreshAndroid 설정은 Android만 지원합니다.")

        if required_text(caps, "appium:automationName").lower() != "uiautomator2":
            raise ValueError("Android driver는 UiAutomator2여야 합니다.")

        for key in ("appium:deviceName", "appium:appPackage", "appium:appActivity"):
            required_text(caps, key)

        for key in ("appium:noReset", "appium:fullReset"):
            if key in caps and type(caps.get(key)) is not bool:
                raise ValueError(f"{key}는 JSON boolean이어야 합니다.")

        if caps.get("appium:noReset", False) and caps.get("appium:fullReset", False):
            raise ValueError("noReset과 fullReset은 동시에 true일 수 없습니다.")

        for key, env_key in (
            ("server_url", "APPIUM_SERVER_URL"),
            ("api_base_url", "APP_API_BASE_URL"),
            ("device_base_url", "APP_DEVICE_BASE_URL"),
        ):
            if env_key in env:
                data[key] = required_text(env, env_key)
            data[key] = validate_url(required_text(data, key), key, key != "server_url")

        for key, default in (("wait_timeout", 3.5), ("context_timeout", 30)):
            value = data.get(key, default)
            if type(value) not in (int, float) or not math.isfinite(value) or value <= 0:
                raise ValueError(f"{key}는 0보다 큰 초 단위 숫자여야 합니다.")

        artifacts_dir = data.get("artifacts_dir", "artifacts")
        if not isinstance(artifacts_dir, str) or not artifacts_dir.strip():
            raise ValueError("artifacts_dir에는 비어 있지 않은 경로가 필요합니다.")

        return cls(
            server_url=data.get("server_url", ""),
            api_base_url=data.get("api_base_url", ""),
            device_base_url=data.get("device_base_url", ""),
            wait_timeout=float(data.get("wait_timeout", 3.5)),
            context_timeout=float(data.get("context_timeout", 30)),
            artifacts_dir=Path(files.read_filepath(Path(artifacts_dir).expanduser())),
            capabilities=caps,
        )
