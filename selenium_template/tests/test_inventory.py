"""商品列表页测试用例。"""
import allure


@allure.epic("SauceDemo 电商")
@allure.feature("商品列表模块")
class TestInventory:
    @allure.story("商品展示")
    @allure.title("列表默认展示 6 个商品")
    @allure.severity(allure.severity_level.NORMAL)
    def test_product_count(self, inventory_page):
        """SauceDemo 商品列表默认应展示 6 个商品。"""
        with allure.step("统计商品数量应为 6"):
            assert inventory_page.product_count() == 6

    @allure.story("加入购物车")
    @allure.title("加入 1 个商品后购物车角标显示 1")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_add_single_item_updates_cart_badge(self, inventory_page):
        """加入一个商品后，购物车角标应显示 1。"""
        with allure.step("将 Sauce Labs Backpack 加入购物车"):
            inventory_page.add_item_to_cart("Sauce Labs Backpack")
        with allure.step("校验购物车角标为 1"):
            assert inventory_page.cart_count() == 1

    @allure.story("加入购物车")
    @allure.title("加入多个商品角标数量累加")
    @allure.severity(allure.severity_level.NORMAL)
    def test_add_multiple_items(self, inventory_page):
        """加入多个商品，角标数量应累加。"""
        with allure.step("加入 Backpack 和 Bike Light"):
            inventory_page.add_item_to_cart("Sauce Labs Backpack")
            inventory_page.add_item_to_cart("Sauce Labs Bike Light")
        with allure.step("校验购物车角标为 2"):
            assert inventory_page.cart_count() == 2

    @allure.story("商品排序")
    @allure.title("按名称 Z→A 排序后列表应为倒序")
    @allure.severity(allure.severity_level.MINOR)
    def test_sort_products_by_name_za(self, inventory_page):
        """按名称 Z→A 排序后，列表应为倒序。"""
        with allure.step("选择排序方式: 名称 Z→A"):
            inventory_page.sort_by("za")
        with allure.step("校验商品名称为倒序排列"):
            names = inventory_page.all_product_names()
            assert names == sorted(names, reverse=True)
