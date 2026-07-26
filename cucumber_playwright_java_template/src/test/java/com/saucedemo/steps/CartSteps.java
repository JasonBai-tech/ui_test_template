package com.saucedemo.steps;

import com.saucedemo.support.TestContext;
import io.cucumber.java.zh_cn.当;
import io.cucumber.java.zh_cn.那么;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * 购物车模块步骤定义 —— 对应 cart.feature（Python 版 cart_steps.py）。
 */
public class CartSteps {

    private final TestContext context;

    public CartSteps(TestContext context) {
        this.context = context;
    }

    @当("进入购物车页面")
    public void openCart() {
        context.cartPage = context.inventoryPage.openCart();
    }

    @那么("购物车应处于购物车页")
    public void onCart() {
        assertTrue(context.cartPage.isLoaded(), "未进入购物车页");
    }

    @那么("购物车条目数应为 {int}")
    public void cartItemCount(int count) {
        assertEquals(count, context.cartPage.itemCount());
    }

    @那么("购物车应包含商品 {string}")
    public void cartContains(String item) {
        assertTrue(context.cartPage.contains(item), "购物车不包含商品: " + item);
    }

    @当("点击继续购物")
    public void continueShopping() {
        context.inventoryPage = context.cartPage.continueShopping();
    }

    @那么("应回到商品列表页")
    public void backToInventory() {
        assertTrue(context.inventoryPage.isLoaded(), "未回到商品列表页");
    }
}
