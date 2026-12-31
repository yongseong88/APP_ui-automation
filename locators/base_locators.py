class BaseLocators():
    def all_grid(self, product_id: int):
        all_card_id = f'[data-testid="product-grid"] [data-id="{product_id}"]'
        return all_card_id

    logo = '[data-testid="logo"]'
    card_list = '[data-testid="product-grid"] [data-testid="product-card"]'
    sold_out = '[data-testid="sold-out"]'
    search = '[data-testid="search"]'
    loading = '[data-testid="loading"]'
    cart_link = '[data-testid="cart-link"]'
