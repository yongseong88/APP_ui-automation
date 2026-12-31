"""Web_ui-automation의 data-testid를 사용하는 앱 WebView 홈 선택자."""

from appium.webdriver.common.appiumby import AppiumBy


class HomeLocators():
    """WebView 컨텍스트에서만 사용하는 홈 요소."""

    def section_grid(self, key: str):
        return (AppiumBy.CSS_SELECTOR, f'[data-testid="section-grid-{key}"]')


    def search_product_name(self, product_id: int) -> tuple[str, str]:
        """검색 결과의 상품 ID에 해당하는 이름 선택자를 반환한다."""
        return (
            AppiumBy.CSS_SELECTOR,
            f'[data-testid="product-grid"] [data-id="{product_id}"] [data-testid="card-name"]',
        )

    def section_prev(self, key: str):
        return (AppiumBy.CSS_SELECTOR, f'[data-testid="section-prev-{key}"]')

    def section_next(self, key: str):
        return (AppiumBy.CSS_SELECTOR, f'[data-testid="section-next-{key}"]')


    def section_cards(self, key: str):
        """지정한 구좌의 현재 상품 카드 선택자를 반환한다."""
        return (AppiumBy.CSS_SELECTOR, f'[data-testid="section-grid-{key}"] [data-testid="product-card"]')



    search = (AppiumBy.CSS_SELECTOR, '[data-testid="search"]')
    # section_cards = (AppiumBy.CSS_SELECTOR, '[data-testid="sections"] [data-testid="product-card"]')
    search_title = (AppiumBy.CSS_SELECTOR, '[data-testid="search-title"]')
    login = (AppiumBy.CSS_SELECTOR, '[data-testid="login-link"]')
    logout = (AppiumBy.CSS_SELECTOR, '[data-testid="logout"]')
    auth_user = (AppiumBy.CSS_SELECTOR, '[data-testid="auth-user"]')
    auth_state = (AppiumBy.CSS_SELECTOR, '[data-testid="login-link"], [data-testid="auth-user"]')