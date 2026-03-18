import minium
import time
from ddt import data, ddt


@ddt
class ChargingRecordTest(minium.MiniTest):
    @data("已结束")  # 只测试一个选项卡便于调试
    def test_enter_detail_page(self, tab_name):
        """终极版：确保进入充电详情页并断言"""
        self.logger.info(f"开始测试 {tab_name} 选项卡")

        # 导航到充电记录页面
        self.app.redirect_to("/page/power_record/power_record")
        self.page.wait_for(4)  # 增加等待时间
        self._verify_page_loaded()

        # 切换到目标选项卡
        self._switch_to_tab(tab_name)

        # 点击第一条记录进入详情页
        self._click_first_record(tab_name)

        # 断言并截图详情页（增强等待机制）
        self._assert_in_detail_page()
        self._take_screenshot("charging_detail")

        # 返回记录页
        self._return_to_record_page()

        self.logger.info("测试完成")

    def _verify_page_loaded(self):
        """验证页面加载（增强版）"""
        for _ in range(3):
            try:
                self.page.get_element(".part1")
                self.logger.info("页面加载成功")
                return
            except:
                self.page.wait_for(1)
        self.fail("页面加载失败")

    def _switch_to_tab(self, tab_name):
        """切换选项卡（增强版）"""
        for _ in range(3):
            try:
                tabs = self.page.get_elements(".part1 > view")
                for tab in tabs:
                    if tab.inner_text == tab_name:
                        tab.click()
                        self.page.wait_for(2)
                        self.logger.info(f"已切换到 {tab_name} 选项卡")
                        return
                self.fail(f"未找到 {tab_name} 选项卡")
            except:
                self.page.wait_for(1)

    def _click_first_record(self, tab_name):
        """点击第一条记录（增强版）"""
        for _ in range(3):
            try:
                # 滚动加载
                self.page.scroll_to(9999, 1000)
                self.page.wait_for(2)

                # 获取记录并点击
                records = self.page.get_elements(".part2")
                self.assertGreater(len(records), 0, "无记录可点击")
                records[0].click()
                self.page.wait_for(4)  # 增加等待时间
                self.logger.info("已点击第一条记录")
                return
            except:
                self.logger.warning("点击记录失败，重试...")
                self.page.wait_for(1)
        self.fail("点击记录失败")

    def _assert_in_detail_page(self):
        """断言进入详情页（增强版）"""
        for _ in range(5):
            try:
                title = self.page.get_element(".TopStatusBar text").inner_text
                self.assertIn("充电", title, f"详情页标题错误: {title}")
                self.logger.info("详情页验证通过")
                return
            except:
                self.logger.warning("详情页未加载，等待...")
                self.page.wait_for(1)
        self.fail("未进入详情页")

    def _return_to_record_page(self):
        """返回记录页（增强版）"""
        for _ in range(3):
            try:
                self.app.navigate_back()
                self.page.wait_for(2)
                self.logger.info("已返回记录页")
                return
            except:
                self.logger.warning("返回失败，重试...")
                self.page.wait_for(1)
        self.fail("返回失败")

    def _take_screenshot(self, name):
        """截图当前页面"""
        try:
            self.app.screenshot(f"screenshots/{name}.png")
            self.logger.info("截图保存成功")
        except:
            self.logger.warning("截图失败")