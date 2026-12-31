"""브라우저 생성 전 테스트 수집 시점에 홈 구좌 케이스를 만든다."""
import pytest
from utilities.File_read import Filereadutil


def section_cases() -> list:
    """JSON의 구좌 키를 테스트 값으로, 표시 이름을 케이스 ID로 사용한다."""
    files = Filereadutil()
    path = files.read_filepath("config", "home_sections.json")
    sections = files.read_file(path)

    if not isinstance(sections, dict) or not sections or any(
        not isinstance(value, str) or not value.strip()
        for pair in sections.items() for value in pair
    ):
        raise ValueError(f"홈 구좌 설정은 비어 있지 않은 키: 이름 형식이어야 합니다: {path}")

    return [pytest.param(key, id=label) for key, label in sections.items()]

def category_cases() -> list:
    """카테고리 slug를 테스트 값으로, 표시 이름을 케이스 ID로 사용한다."""
    files = Filereadutil()
    path = files.read_filepath("config", "categories.json")
    data = files.read_file(path)

    if not isinstance(data, dict) or "items" not in data:
        raise ValueError(f"카테고리 설정에 items가 없습니다: {path}")

    categories = data.get("items", [])

    if not isinstance(categories, list) or not categories:
        raise ValueError(f"카테고리 목록은 비어 있지 않은 리스트여야 합니다: {path}")

    for category in categories:
        if not isinstance(category, dict) or any(
            field not in category
            or not isinstance(category.get(field, ""), str)
            or not category.get(field, "").strip()
            for field in ("slug", "name")
        ):
            raise ValueError(
                f"카테고리에 비어 있지 않은 slug와 name이 필요합니다: {path}"
            )

    return [
        pytest.param(
            category.get("slug", ""),
            id=category.get("name", ""),
        )
        for category in categories
    ]



def category_sort_cases() -> list:
    return [
        pytest.param("price", "asc", id="낮은 가격순"),
        pytest.param("price", "desc", id="높은 가격순"),
        pytest.param("name", "asc", id="이름순"),
        pytest.param("id", "asc", id="기본순")
    ]

