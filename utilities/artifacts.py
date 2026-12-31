"""실패 원인을 가리지 않고 화면과 페이지 소스를 저장한다."""

import re
from pathlib import Path
from uuid import uuid4

from utilities.logger import get_logger

logger = get_logger(__name__)


def save_failure_artifacts(driver, directory: Path, nodeid: str, phase: str) -> list:
    """실패 시 PNG와 현재 컨텍스트 소스를 서로 독립적으로 저장한다."""
    saved = []
    try:
        directory.mkdir(parents=True, exist_ok=True)
    except OSError:
        logger.exception("실패 아티팩트 디렉토리 생성 실패")
        return saved
    name = re.sub(r"[^\w.-]+", "_", nodeid)[-120:]
    prefix = directory / f"{name}-{phase}-{uuid4().hex[:8]}"
    try:
        path = Path(f"{prefix}.png")
        path.write_bytes(driver.get_screenshot_as_png())
        saved.append(path)
    except Exception:
        logger.exception("실패 스크린샷 저장 실패")
    try:
        path = Path(f"{prefix}.xml")
        path.write_text(driver.page_source, encoding="utf-8")
        saved.append(path)
    except Exception:
        logger.exception("실패 페이지 소스 저장 실패")
    return saved
