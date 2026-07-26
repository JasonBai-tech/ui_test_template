"""购物车测试用例。演示跨页面对象的端到端流程。"""
import allure


@allure.epic("SauceDemo 电商")
@allure.feature("购物车模块")
class TestCart:
    @allure.story("查看购物车")
    @allure.title("加入商品后购物车能看到该商品")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_added_item_shows_in_cart(self, inventory_page):
        """加入商品后进入购物车，应能看到该商品。"""
        item = "Sauce Labs Backpack"
        with allure.step(f"将 {item} 加入购物车"):
            inventory_page.add_item_to_cart(item)

        with allure.step("进入购物车页面"):
            cart = inventory_page.open_cart()          # 返回 CartPage 对象
            assert cart.is_loaded()
        with allure.step("校验购物车含该商品且数量为 1"):
            assert cart.item_count() == 1
            assert cart.contains(item)

    @allure.story("继续购物")
    @allure.title("点击 Continue Shopping 返回商品列表页")
    @allure.severity(allure.severity_level.NORMAL)
    def test_continue_shopping_returns_to_inventory(self, inventory_page):
        """购物车点击 Continue Shopping 应回到商品列表页。"""
        with allure.step("加入商品并进入购物车"):
            inventory_page.add_item_to_cart("Sauce Labs Bike Light")
            cart = inventory_page.open_cart()

        with allure.step("点击 Continue Shopping 并校验回到商品列表页"):
            back_to_inventory = cart.continue_shopping()
            assert back_to_inventory.is_loaded()
