"""로그인 계정과 검증 문구를 UI 코드에서 분리한다."""

import os

from utilities.File_read import Filereadutil
from utilities.settings import required_text


class LoginData:
    """기본 공개 데모 계정과 환경별 테스트 계정을 제공한다."""

    def account(self) -> dict:
        """환경변수를 우선 사용하고 비어 있는 계정 설정을 거부한다."""
        data = {
            "username": os.environ.get("APP_TEST_USERNAME", "demo"),
            "password": os.environ.get("APP_TEST_PASSWORD", "demo1234!"),
            "invalid_password": os.environ.get("APP_TEST_INVALID_PASSWORD", "invalid-password!"),
        }
        for key in ("username", "password", "invalid_password"):
            required_text(data, key)
        if data.get("password", "") == data.get("invalid_password", ""):
            raise ValueError("실패 테스트용 비밀번호는 정상 비밀번호와 달라야 합니다.")
        return data

    def messages(self) -> dict:
        """로그인 검증 문구의 필수 키와 문자열을 확인한다."""
        files = Filereadutil()
        data = files.read_file(files.read_filepath("config", "ui.json"))
        if "login" not in data or not isinstance(data.get("login"), dict):
            raise ValueError("UI 설정에 login 객체가 없습니다.")
        login = data.get("login", {})
        for key in ("guest", "invalid_message"):
            required_text(login, key)
        return login
