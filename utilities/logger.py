"""pytest의 로그 설정을 공유하는 모듈별 로거."""

import logging


def get_logger(name: str) -> logging.Logger:
    """중복 핸들러를 생성하지 않고 프로젝트 로거를 반환한다."""
    return logging.getLogger(f"app_ui_automation.{name}")
