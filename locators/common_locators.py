"""모든 페이지가 공유하는 공통 로케이터."""
from appium.webdriver.common.appiumby import AppiumBy
from utilities.logger import get_logger


class CommonLocators():
    logger = get_logger(__name__)

    logo = (AppiumBy.CSS_SELECTOR, '[data-testid="logo"]')
    product_cards = (AppiumBy.CSS_SELECTOR, '[data-testid="product-card"]')
    card_list = (AppiumBy.CSS_SELECTOR, '[data-testid="product-grid"] [data-testid="product-card"]')
    sold_out = (AppiumBy.CSS_SELECTOR, '[data-testid="sold-out"]')
    search = (AppiumBy.CSS_SELECTOR, '[data-testid="search"]')
    loading = (AppiumBy.CSS_SELECTOR, '[data-testid="loading"]')
    cart_link = (AppiumBy.CSS_SELECTOR, '[data-testid="cart-link"]')

    def product_card(self, product_id: int, section_key=None) -> tuple[str, str]:
        """구좌 또는 카테고리의 지정 상품 카드 선택자를 반환한다."""
        try:
            if section_key is not None:
                return (
                    AppiumBy.CSS_SELECTOR,
                    f'[data-testid="section-grid-{section_key}"] [data-id="{product_id}"]',
                )

            return (AppiumBy.CSS_SELECTOR, f'[data-id="{product_id}"]')

        except Exception:
            self.logger.exception(
                "상품 로케이터 생성 실패: 구좌=%s, 상품코드=%s",
                section_key, product_id,
            )
            raise


    def product_card_fields(self, product_id: int, section_key=None) -> dict[str, tuple[str, str]]:
        """구좌와 상품 ID로 범위를 한정한 상품명·가격 정보 로케이터."""

        try:
            _, card = self.product_card(product_id, section_key)

            return {
                "name": (AppiumBy.CSS_SELECTOR, f'{card} [data-testid="card-name"]'),
                "discount_pct": (AppiumBy.CSS_SELECTOR, f'{card} [data-testid="discount"]'),
                "original_price": (AppiumBy.CSS_SELECTOR, f'{card} .original'),
                "price": (AppiumBy.CSS_SELECTOR, f'{card} [data-testid="price"]'),
            }

        except Exception:
            self.logger.exception(
                "상품 필드 조회 실패: 구좌=%s, 상품코드=%s",
                section_key, product_id,
            )
            raise


    def product_detail_fields(self, product_id: int) -> dict[str, tuple[str, str]]:
        """구좌와 상품 ID로 범위를 한정한 상품명·가격 정보 로케이터."""

        try:
            return {
                # 상품 정보
                "name": (AppiumBy.CSS_SELECTOR, '[data-testid="detail-name"]'),
                "unit": (AppiumBy.CSS_SELECTOR, "#unit"),
                "discount_pct": (AppiumBy.CSS_SELECTOR, "#price-row .discount"),
                "price": (AppiumBy.CSS_SELECTOR, '[data-testid="detail-price"]'),
                "original_price": (AppiumBy.CSS_SELECTOR, "#price-row .original"),
                "description": (AppiumBy.CSS_SELECTOR, '[data-testid="detail-desc"]'),
            }

        except Exception:
            self.logger.exception(
                "상품 필드 조회 실패: 상품코드=%s",
                product_id
            )
            raise
