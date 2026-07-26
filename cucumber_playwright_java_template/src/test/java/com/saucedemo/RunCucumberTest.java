package com.saucedemo;

import org.junit.platform.suite.api.ConfigurationParameter;
import org.junit.platform.suite.api.IncludeEngines;
import org.junit.platform.suite.api.SelectClasspathResource;
import org.junit.platform.suite.api.Suite;

import static io.cucumber.junit.platform.engine.Constants.GLUE_PROPERTY_NAME;
import static io.cucumber.junit.platform.engine.Constants.PLUGIN_PROPERTY_NAME;

/**
 * Cucumber 测试套件入口（对应 Python 版由 behave 命令扫描 features/ 的角色）。
 *
 * <p>用 JUnit 5 Platform Suite 声明：让 cucumber 引擎去扫描 classpath 下的 features 目录，
 * glue（步骤定义 + 钩子）在 com.saucedemo 包下。运行方式：{@code mvn test}。</p>
 *
 * <p>运行期可用 -D 参数进一步筛选（透传给 Cucumber）：</p>
 * <pre>
 *   mvn test -Dcucumber.filter.tags="@cart"        # 按标签
 *   mvn test -Dcucumber.filter.name="登录"          # 按场景名关键字
 * </pre>
 *
 * <p>更多默认配置（plugin/发布开关等）见 src/test/resources/junit-platform.properties。</p>
 */
@Suite
@IncludeEngines("cucumber")
@SelectClasspathResource("features")
@ConfigurationParameter(key = GLUE_PROPERTY_NAME, value = "com.saucedemo")
@ConfigurationParameter(
        key = PLUGIN_PROPERTY_NAME,
        value = "pretty, io.qameta.allure.cucumber7jvm.AllureCucumber7Jvm")
public class RunCucumberTest {
}
