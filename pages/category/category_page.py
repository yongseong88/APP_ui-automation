"""카테고리 페이지 ('/category/{slug}')."""
from selenium.webdriver.support.ui import WebDriverWait

from pages.base_page import BasePage
from pages.commons.common_action import CommonAction
from locators.category_locators import CategoryLocators
from locators.common_locators import CommonLocators


from pages.commons.common_data import Commondata
from utilities.logger import get_logger


class CategoryPage(BasePage):
    logger = get_logger(__name__)

    def __init__(self, driver, settings):

        try:
            super().__init__(driver, settings)
            self.common_action = CommonAction(self.driver, settings)
            self.category_locator = CategoryLocators()
            self.common_locator = CommonLocators()

        except Exception:
            self.logger.exception("CategoryPage.__init__ 실패")
            raise

    def select_sort(self, value: str) -> tuple[str, str]:
        """화면에 선택한 정렬값을 API의 정렬 키와 방향으로 반환한다."""
        self.element_dropdown(self.category_locator.sort_dropdown, value)
        self.wait_hidden(self.common_locator.loading)
        sort_key, order = value.split(":")
        return sort_key, order

    def default_sort(self) -> tuple[str, str]:
        """기본순으로 정렬한다."""
        return self.select_sort(self.category_locator.default_sort)

    def price_asc_sort(self) -> tuple[str, str]:
        """낮은 가격순으로 정렬한다."""
        return self.select_sort(self.category_locator.price_asc)

    def price_desc_sort(self) -> tuple[str, str]:
        """높은 가격순으로 정렬한다."""
        return self.select_sort(self.category_locator.price_desc)

    def name_asc_sort(self) -> tuple[str, str]:
        """이름순으로 정렬한다."""
        return self.select_sort(self.category_locator.name_asc)

    def scroll_to_product(self, product_id: int, target_page: int) -> None:
        """WebView 목록에 다음 묶음이 추가될 때마다 확인하고 대상 카드를 화면 중앙으로 옮긴다."""
        target = self.common_locator.product_card(product_id)
        last_card = self.category_locator.last_product_card
        for page in range(1, target_page):
            if self.is_displayed(target, timeout=0):
                break
            last_id = self.get_element_attribute(last_card, "data-id")
            assert last_id, f"목록의 마지막 상품 ID 누락: page={page}"
            self.scroll_to_element(self.category_locator.category_sentinel)
            WebDriverWait(self.driver, self.settings.wait_timeout, poll_frequency=0.2).until(
                lambda _: self.get_element_attribute(last_card, "data-id") != last_id,
                message=f"다음 상품 목록 로딩 실패: page={page + 1}, 마지막 상품={last_id}",
            )
        self.scroll_to_element(target)

    def category_product_display(self, product_id: int) -> bool:
        """현재 화면의 세로 범위에 상품 카드 전체가 들어오는지 확인한다."""


        web_root_locator = self.category_locator.web_root
        header_locator = self.category_locator.site_header


        product_locator = self.common_locator.product_card(
            product_id
        )

        grid_locator = self.category_locator.category_product_grid

        return self.within_bounds(
            web_root_locator,
            header_locator,
            product_locator,
            grid_locator,
            size="height"
        )





    # def select_product_size(self, page_size: int):
    #     """페이지당 상품 수를 선택하고 목록과 페이지 정보가 갱신될 때까지 기다린다."""
    #
    #     dropdown = self.get_element_by_locator(self.category_locator.page_size_dropdown)
    #     assert dropdown.is_enabled(), (f"{dropdown.get_by_text()} 페이지 버튼이 비활성화되어 있습니다.")
    #     dropdown.select_option(str(page_size))
    #
    #
    # def page_number_click(self, number: int) -> None:
    #     """대상 번호가 있는 5개 묶음으로 이동한 뒤 번호 버튼을 누른다."""
    #     assert type(number) is int and number > 0, "페이지 번호는 양수여야 합니다."
    #     self.wait_visible(self.category_locator.current_page)
    #     current = self.get_element_by_locator(self.category_locator.current_page)
    #     current_number = int(self.get_element_attribute(current, "data-page"))
    #     target_group = (number - 1) // 5
    #     while (current_number - 1) // 5 != target_group:
    #         current_group = (current_number - 1) // 5
    #         if current_group < target_group:
    #             self.next_page_click()
    #             expected_page = (current_group + 1) * 5 + 1
    #         else:
    #             self.previous_page_click()
    #             expected_page = (current_group - 1) * 5 + 1
    #         self.assert_attribute(current, "data-page", str(expected_page))
    #         current_number = expected_page
    #
    #     page_num_button = self.get_element_by_locator(self.category_locator.page_number(number))
    #     self.page_navigation_click(page_num_button)
    #
    # def next_page_click(self):
    #     """다음 5개 페이지 묶음의 첫 페이지로 이동한다."""
    #     self.page_navigation_click(self.category_locator.page_next)
    #
    # def previous_page_click(self):
    #     """이전 5개 페이지 묶음의 첫 페이지로 이동한다."""
    #     self.page_navigation_click(self.category_locator.page_previous)













    # def check_page_size_display(self, page_size: int, expected_count: int, total: int):
    #     """선택된 개수, 화면 상품 카드 수, 전체 상품 수 표시를 검증한다."""
    #     dropdown = self.get_element_by_locator(self.category_locator.page_size_dropdown)
    #     cards = self.get_element_by_locator(self.category_locator.product_cards)
    #
    #     self.assert_value(dropdown, str(page_size))
    #     self.wait_visible(self.category_locator.product_grid)
    #     self.check_count(cards, expected_count)
    #     assert self.check_text(self.category_locator.page_total, f"총 {total}개"), \
    #         f"전체 상품 수 표시 불일치: 기대={total}개"

    # def get_available_product_ids(self) -> list[int]:
    #     """현재 카테고리 페이지에 표시된 품절이 아닌 상품 ID를 반환한다."""
    #     self.wait_loaded(self.bl.loading)
    #     self.wait_visible(self.category_locator.product_cards, index=0)
    #     available_cards = self.filter_elements_without(
    #         self.category_locator.product_cards, self.common_locator.sold_out,
    #     )
    #
    #     product_ids = []
    #     for card in self.get_visible_elements(available_cards):
    #         product_id = self.get_element_attribute(card, "data-id")
    #         assert product_id and product_id.isdecimal() and int(product_id) > 0, \
    #             f"카테고리 상품 카드의 ID가 올바르지 않습니다: {product_id!r}"
    #         product_ids.append(int(product_id))
    #
    #     assert len(product_ids) == len(set(product_ids)), "카테고리 화면에 중복 상품이 있습니다."
    #     return product_ids


    # def check_pagination_display(self, page_number: int, page_size: int,
    #                              total_pages: int, product_ids: list[int]):
    #     """URL, 현재/마지막 페이지, 버튼 상태와 화면 상품 ID 순서를 검증한다."""
    #     query = parse_qs(urlsplit(self.page.url).query)
    #     assert query.get("page", []) == [str(page_number)], \
    #         f"URL 페이지 번호 불일치: 기대={page_number}, URL={self.page.url}"
    #     assert query.get("size", []) == [str(page_size)], \
    #         f"페이지 이동 후 개수 설정이 유지되지 않음: 기대={page_size}, URL={self.page.url}"
    #
    #     current = self.get_element_by_locator(self.category_locator.current_page)
    #     self.check_count(current, 1)
    #     self.assert_attribute(current, "data-page", str(page_number))
    #     self.assert_text(current, str(page_number))
    #     self.wait_visible(self.category_locator.page_number(total_pages))
    #
    #     previous = self.get_element_by_locator(self.category_locator.page_previous)
    #     following = self.get_element_by_locator(self.category_locator.page_next)
    #     if page_number == 1:
    #         self.assert_disabled(previous)
    #     else:
    #         self.assert_enabled(previous)
    #     if page_number == total_pages:
    #         self.assert_disabled(following)
    #     else:
    #         self.assert_enabled(following)
    #
    #     cards = self.get_element_by_locator(self.category_locator.product_cards)
    #     actual_ids = [self.get_element_attribute(card, "data-id") for card in cards.all()]
    #     expected_ids = [str(product_id) for product_id in product_ids]
    #     assert actual_ids == expected_ids, \
    #         f"페이지 상품 ID/순서 불일치: 페이지={page_number}, 기대={expected_ids}, 실제={actual_ids}"



        # return target_prd_category



    # def category_product_display(self, product_id):
    #     """현재 구좌 묶음에 지정한 상품이 보이는지 반환한다."""
    #
    #     return self.is_displayed(self.common_locator.product_card(product_id), timeout=5000)


    # def category_product_click(self, product_id):
    #     self.common_action.product_select(product_id)
    #     # product_category = self.product_info.get("product_category", "")
    #     # target_prd_category = self.common_action.category_selected(product_category)
    #     # return target_prd_category


    # def category_product_selected(self, product_id):
    #     """카테고리 진입 후 현재 페이지에 표시된 구매 가능한 상품을 선택한다."""
    #     self.common_action.product_select(product_id)
    #     # self.common_action.select_visible_product(self.bl.card_list)
    #     # self.target_category_click(product_category)
    #     # return self.common_action.select_visible_product(self.bl.card_list)


    # def category_selected(self):
    #     all_product = self.common_data.get_available_product()
    #     target_prd_category = all_product.get("product_category", "")
    #     category_keyword = self.category_locator.category(target_prd_category)
    #
    #     self.common_action.wait_products_loaded()
    #     self.get_element_by_locator(category_keyword).click()
    #     self.wait_loaded(self.bl.loading)
    #
    #     # API 검증에서 재사용할 수 있도록 선택된 카테고리 slug 반환
    #     return target_prd_category
    #

    # def open(self, slug: str) -> "CategoryPage":
    #     super().open(f"/category/{slug}")
    #     return self

    # def price_values(self) -> list[int]:
    #     """화면에 표시된 가격 텍스트('3,900원')를 정수 리스트로 변환."""
    #     return [
    #         int(t.replace(",", "").replace("원", ""))
    #         for t in self.prices.all_inner_texts()
    #     ]
