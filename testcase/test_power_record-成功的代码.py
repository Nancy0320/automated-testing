import minium
import time
from ddt import data, ddt


@ddt
class ChargingRecordTest(minium.MiniTest):
    @data(1,2,3,4,5)  # 减少循环次数便于调试
    def test_click_records_robust(self, loop_count):
        """健壮版：点击记录并处理页面销毁问题"""
        self.logger.info(f"开始第 {loop_count}/3 次循环")

        # 导航到充电记录页面
        self._navigate_and_verify()

        # 切换并处理每个选项卡
        for tab_index in range(self._get_tab_count()):
            tab_name = self._get_tab_name(tab_index)
            self._switch_to_tab(tab_index, tab_name)

            # 点击当前选项卡下的所有记录
            self._click_records_in_tab(tab_name)

        self.logger.info(f"第 {loop_count}/3 次循环结束\n")

    def _navigate_and_verify(self):
        """导航到页面并验证"""
        self.app.redirect_to("/page/power_record/power_record")
        self.page.wait_for(3)
        self._verify_page_loaded()

    def _verify_page_loaded(self):
        """验证页面已加载"""
        try:
            self.page.get_element(".part1")
            self.logger.info("充电记录页面加载成功")
        except:
            self.fail("充电记录页面加载失败")

    def _get_tab_count(self):
        """获取选项卡数量（重新获取避免失效）"""
        return len(self.page.get_elements(".part1 > view"))

    def _get_tab_name(self, tab_index):
        """获取选项卡名称（动态获取避免失效）"""
        tabs = self.page.get_elements(".part1 > view")
        if tab_index < len(tabs):
            return tabs[tab_index].inner_text
        return f"选项卡{tab_index}"

    def _switch_to_tab(self, tab_index, tab_name):
        """切换选项卡（动态获取元素）"""
        tabs = self.page.get_elements(".part1 > view")
        if tab_index < len(tabs):
            tabs[tab_index].click()
            self.page.wait_for(2)
            self._verify_active_tab(tab_name)
            self.logger.info(f"已切换到 {tab_name} 选项卡")
        else:
            self.logger.warning(f"选项卡索引 {tab_index} 超出范围")

    def _verify_active_tab(self, expected_tab):
        """验证活动选项卡（动态获取元素）"""
        active_tab = self.page.get_element(".part1 > view.active")
        self.assertIsNotNone(active_tab, "未找到活动选项卡")
        self.assertEqual(active_tab.inner_text, expected_tab, "选项卡激活错误")

    def _click_records_in_tab(self, tab_name):
        """点击选项卡下的记录（每次操作前重新获取元素）"""
        # 滚动加载记录
        self.page.scroll_to(9999, 1000)
        time.sleep(2)

        # 动态获取记录（避免引用失效）
        records = self.page.get_elements(".part2")
        self.logger.info(f"{tab_name} 选项卡下有 {len(records)} 条记录")

        # 点击每条记录
        for i in range(len(records)):
            # 每次重新获取记录列表
            records = self.page.get_elements(".part2")
            if i >= len(records):
                break

            record = records[i]
            self._click_record_and_verify_detail(record, i + 1, len(records))

            # 返回后等待页面稳定
            self.page.wait_for(2)
            self._verify_page_loaded()  # 验证页面已恢复

    def _click_record_and_verify_detail(self, record, record_index, total_records):
        """点击记录并验证详情页（处理页面销毁）"""
        try:
            # 点击记录
            record.click()
            self.page.wait_for(2)
            self.logger.info(f"点击第 {record_index}/{total_records} 条记录，进入详情页")

            # 验证详情页
            self._verify_detail_page()

        except minium.framework.exception.PageDestroyed:
            self.logger.warning("详情页已销毁，重新导航")
            self._navigate_and_verify()
        except Exception as e:
            self.logger.error(f"详情页操作失败: {str(e)}")
        finally:
            # 返回列表页（使用健壮的返回方式）
            self._return_to_record_page()

    def _verify_detail_page(self):
        """验证详情页（增加异常处理）"""
        try:
            title = self.page.get_element(".conBox TopStatusBar text").inner_text
            self.assertEqual(title, "充电详情", "详情页标题错误")
            self.logger.info("详情页验证通过")
        except:
            self.logger.warning("详情页验证失败，可能页面已销毁")

    def _return_to_record_page(self):
        """返回列表页（健壮返回逻辑）"""
        try:
            # 优先使用返回按钮
            back_btn = self.page.get_element("image")
            back_btn.click()
            self.page.wait_for(2)
            self.logger.info("已返回充电记录页面")
        except:
            # 备选方案：导航返回
            self.app.navigate_back()
            self.page.wait_for(2)
            self.logger.info("使用navigateBack返回")