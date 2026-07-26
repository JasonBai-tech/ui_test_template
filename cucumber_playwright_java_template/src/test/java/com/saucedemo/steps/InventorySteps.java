package com.saucedemo.steps;

import com.saucedemo.support.TestContext;
import io.cucumber.java.zh_cn.当;
import io.cucumber.java.zh_cn.那么;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;

/**
 * 商品列表模块步骤定义 —— 对应 inventory.feature 和 highlight_demo.feature（Python 版 inventory_steps.py）。
 *
 * <p>其中「将商品加入购物车」等步骤也被 cart.feature 复用（步骤全局共享）。</p>
 */
public class InventorySteps {

    private final TestContext context;

    public InventorySteps(TestContext context) {
        this.context = context;
    }

    @那么("商品数量应为 {int}")
    public void productCount(int count) {
        assertEquals(count, context.inventoryPage.productCount());
    }

    @当("将商品 {string} 加入购物车")
    public void addToCart(String item) {
        context.inventoryPage.addItemToCart(item);
    }

    @那么("购物车角标应为 {int}")
    public void cartBadge(int count) {
        assertEquals(count, context.inventoryPage.cartCount());
    }

    @当("选择排序方式 {string}")
    public void sortBy(String value) {
        context.inventoryPage.sortBy(value);
    }

    @那么("商品名称应按倒序排列")
    public void sortedDesc() {
        List<String> names = context.inventoryPage.allProductNames();
        List<String> expected = new ArrayList<>(names);
        expected.sort(Comparator.reverseOrder());
        assertEquals(expected, names, "商品名称未按倒序排列: " + names);
    }

    @那么("按文本 {string} 过滤商品卡片应恰好匹配 {int} 张")
    public void filterByText(String text, int count) {
        int matched = context.inventoryPage.countHasText(".inventory_item", text);
        assertEquals(count, matched,
                "按文本 '" + text + "' 过滤到 " + matched + " 张，期望 " + count + " 张");
    }
}
