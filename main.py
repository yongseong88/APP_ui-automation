"""프로젝트 설정으로 pytest를 실행하는 진입점."""

import sys
from pathlib import Path

import pytest


def main() -> int:
    """전달받은 옵션으로 테스트를 실행하고 pytest 종료 코드를 반환한다."""
    root = Path(__file__).resolve().parent
    arguments = sys.argv[1:] or [str(root / "tests" / "app")]
    return pytest.main(["-c", str(root / "pytest.ini"), *arguments])


if __name__ == "__main__":
    raise SystemExit(main())
