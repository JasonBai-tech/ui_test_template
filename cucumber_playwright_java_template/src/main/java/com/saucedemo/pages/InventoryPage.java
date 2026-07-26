package com.saucedemo.pages;

import org.openqa.selenium.WebDriver;

import java.util.List;

/**
 * 商品列表页面对象（Selenium 版）。登录成功后进入 /inventory.html，即 Python 版 pages/inventory_page.py。
 */
public class InventoryPage extends BasePage {

    // ---- 元素定位符 ----
    private static final String TITLE = ".title";                                     // 页面标题 "Products"
    private static final String INVENTORY_ITEM = ".inventory_item";                   // 单个商品卡片
    private static final String ITEM_NAME = ".inventory_item_name";                   // 商品名
    private static final String CART_BADGE = ".shopping_cart_badge";                  // 购物车角标数字
    private static final String CART_LINK = ".shopping_cart_link";                    // 购物车入口
    private static final String SORT_DROPDOWN = "[data-test='product-sort-container']"; // 排序下拉框

    public InventoryPage(WebDriver driver) {
        super(driver);
    }

    /** 通过 URL 判断是否已进入商品列表页。 */
    public boolean isLoaded() {
        return getUrl().contains("inventory.html");
    }

    /** 当前展示的商品数量。 */
    public int productCount() {
        return count(INVENTORY_ITEM);
    }

    /**
     * 把指定商品加入购物车。
     *
     * <p>技巧：SauceDemo 的每个「Add to cart」按钮 id 是根据商品名生成的，
     * 例如 add-to-cart-sauce-labs-backpack。这里演示动态定位。</p>
     */
    public InventoryPage addItemToCart(String itemName) {
        String itemId = itemName.toLowerCase().replace(" ", "-");
        click("[data-test='add-to-cart-" + itemId + "']");
        return this;
    }

    /** 读取购物车角标数字；为空时返回 0。 */
    public int cartCount() {
        if (isVisible(CART_BADGE)) {
            return Integer.parseInt(textOf(CART_BADGE));
        }
        return 0;
    }

    /** 进入购物车页面，返回 CartPage 对象。 */
    public CartPage openCart() {
        click(CART_LINK);
        return new CartPage(driver);
    }

    /** 按下拉框排序。value 可选：az / za / lohi / hilo */
    public InventoryPage sortBy(String value) {
        selectOption(SORT_DROPDOWN, value);
        return this;
    }

    /** 返回所有商品名称列表。 */
    public List<String> allProductNames() {
        return allTexts(ITEM_NAME);
    }
}
