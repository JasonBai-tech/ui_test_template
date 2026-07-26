package com.saucedemo.pages;

import org.openqa.selenium.WebDriver;

import java.util.List;

/**
 * 购物车页面对象（Selenium 版）。对应 /cart.html，即 Python 版 pages/cart_page.py。
 */
public class CartPage extends BasePage {

    // ---- 元素定位符 ----
    private static final String CART_ITEM = ".cart_item";               // 购物车中的每一项
    private static final String ITEM_NAME = ".inventory_item_name";     // 商品名
    private static final String CONTINUE_SHOPPING = "[data-test='continue-shopping']";
    private static final String CHECKOUT_BUTTON = "[data-test='checkout']";

    public CartPage(WebDriver driver) {
        super(driver);
    }

    public boolean isLoaded() {
        return getUrl().contains("cart.html");
    }

    /** 购物车内商品条目数。 */
    public int itemCount() {
        return count(CART_ITEM);
    }

    /** 购物车内所有商品名称。 */
    public List<String> itemNames() {
        return allTexts(ITEM_NAME);
    }

    /** 购物车是否包含某商品。 */
    public boolean contains(String itemName) {
        return itemNames().contains(itemName);
    }

    /** 返回商品列表页。 */
    public InventoryPage continueShopping() {
        click(CONTINUE_SHOPPING);
        return new InventoryPage(driver);
    }
}
