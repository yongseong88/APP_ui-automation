"""카테고리 페이지 로케이터."""
from appium.webdriver.common.appiumby import AppiumBy


class CategoryLocators():
    web_root = (AppiumBy.CSS_SELECTOR, "html")
    site_header = (AppiumBy.CSS_SELECTOR, "header.site")
    sort_dropdown = (AppiumBy.CSS_SELECTOR, '[data-testid="sort"]')
    default_sort = "id:asc"
    price_asc = "price:asc"
    price_desc = "price:desc"
    name_asc = "name:asc"

    def category(self, text):
        return (AppiumBy.CSS_SELECTOR, f'[data-testid="cat-{text}"]')

    def category_product_sort(self, sort_key, order):
        return f'{sort_key}:{order}'

    category_product_grid = (AppiumBy.CSS_SELECTOR, '[data-testid="product-grid"]')
    category_product_cards = (AppiumBy.CSS_SELECTOR, '[data-testid="product-grid"] [data-testid="product-card"]')
    last_product_card = (AppiumBy.CSS_SELECTOR, '[data-testid="product-grid"] [data-testid="product-card"]:last-child')
    category_sentinel = (AppiumBy.CSS_SELECTOR, '[data-testid="category-sentinel"]')


    # def category_product_card(self, product_id: int) -> tuple[str, str]:
    #     """카테고리 상품 목록 안에서 해당 ID의 카드만 찾는다."""
    #     by, cards = self.category_product_cards
    #     return by, f'{cards}[data-id="{product_id}"]'

    page_size_dropdown = '[data-testid="page-size"]'
    pagination_bar = '[data-testid="pagination-bar"]'
    pagination = '[data-testid="pagination"]'
    current_page = '[data-testid="pagination"] [aria-current="page"]'
    page_previous = '[data-testid="page-prev"]'
    page_next = '[data-testid="page-next"]'
    page_total = '[data-testid="page-total"]'
    product_grid = '[data-testid="product-grid"]'


    def page_number(self, number: int):
        return f'[data-testid="page-{number}"]'

    # def category_card_fields(self, product_id: int) -> dict[str, str]:
    #     """구좌와 상품 ID로 범위를 한정한 상품명·가격 정보 로케이터."""
    #     card = self.category_card(product_id)
    #     return {
    #         "name": f'{card} [data-testid="card-name"]',
    #         "discount_pct": f'{card} [data-testid="discount"]',
    #         "original_price": f'{card} .original',
    #         "price": f'{card} [data-testid="price"]',
    #     }


    # sort_dropdown = "sort"
    # TITLE = "category-title"
    # PRODUCT_CARD = "product-card"
    # PRICE = "price"
