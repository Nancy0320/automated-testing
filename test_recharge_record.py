import minium
import time
from ddt import data, ddt


@ddt
class ChargingRecordTest(minium.MiniTest):
    TABS_TO_TEST = ["消费记录", "充值记录"]
    SCROLL_DISTANCE = 3000  # 单次滚动距离
    MAX_IDLE_SCROLLS = 3  # 最大无数据滚动次数
    MAX_SCROLL_ATTEMPTS = 10  # 最大总滚动尝试次数

    def setUp(self):
        """导航到我的钱包页面"""
        self.app.redirect_to("/page/my_wallet/my_wallet")
        self.page.wait_for(2)
        self.logger.info("已导航到我的钱包页面")
        self._wait_for_page_stable()

    @data(*TABS_TO_TEST)
    def test_tab_operations(self, tab_name):
        """测试选项卡切换和记录滚动加载（最终修复版）"""
        self.logger.info(f"开始测试 {tab_name} 选项卡")

        # 切换到目标选项卡
        self._switch_to_tab(tab_name)

        # 滚动加载所有记录
        self._scroll_to_load_all_records(tab_name)

        self.logger.info(f"{tab_name} 选项卡测试完成")

    def _wait_for_page_stable(self):
        """等待页面稳定加载"""
        self.page.wait_for(2)  # 使用wait_for替代wait_for_element
        self.logger.info("页面加载完成")

    def _switch_to_tab(self, tab_name):
        """切换到指定选项卡（最终修复版）"""
        tab_mapping = {"消费记录": 1, "充值记录": 2}
        target_id = tab_mapping.get(tab_name)
        if not target_id:
            self.fail(f"未找到 {tab_name} 选项卡映射")

        selector = f".part3 .p31[data-id='{target_id}']"
        try:
            tab = self.page.get_element(selector)

            # 检查是否已激活
            if "active" in tab.attribute("class")[0]:
                self.logger.info(f"{tab_name} 选项卡已激活")
                return

            # 点击选项卡
            tab.click()
            self.page.wait_for(1)  # 等待切换完成

            # 验证是否激活（使用固定等待时间）
            self.page.wait_for(0.5)  # 等待DOM更新

            # 重新获取元素验证激活状态
            active_tab = self.page.get_element(selector)
            if "active" in active_tab.attribute("class")[0]:
                self.logger.info(f"成功切换到 {tab_name} 选项卡")
            else:
                self.fail(f"{tab_name} 选项卡未激活")

        except Exception as e:
            self.fail(f"切换选项卡失败: {str(e)}")

    def _scroll_to_load_all_records(self, tab_name):
        """滚动加载所有记录（最终修复版）"""
        scroll_selector = ".scroll-view"
        try:
            scroll_view = self.page.get_element(scroll_selector)

            records_count = 0
            idle_scrolls = 0
            total_attempts = 0

            while True:
                # 获取当前记录数
                current_records = self._get_records()
                current_count = len(current_records)
                self.logger.info(f"当前记录数: {current_count}")

                # 滚动到底部
                scroll_view.scroll_to(self.SCROLL_DISTANCE, 0)
                self.page.wait_for(0.8)  # 使用wait_for替代

                # 检查是否有新数据
                new_records = self._get_records()
                new_count = len(new_records)

                # 动态终止条件
                if new_count == current_count:
                    idle_scrolls += 1
                    self.logger.info(f"无新数据，连续无数据滚动次数: {idle_scrolls}")
                else:
                    idle_scrolls = 0  # 重置无数据计数
                    self.logger.info(f"加载新数据: {new_count - current_count} 条")

                # 检查是否显示"没有更多数据"
                if self._is_no_more_data_loaded():
                    self.logger.info("检测到'没有更多数据'提示")
                    break

                # 滚动距离动态调整
                self.SCROLL_DISTANCE = min(self.SCROLL_DISTANCE * 1.5, 10000)

                # 增加总尝试次数
                total_attempts += 1

                # 终止条件
                if idle_scrolls >= self.MAX_IDLE_SCROLLS or total_attempts >= self.MAX_SCROLL_ATTEMPTS:
                    self.logger.info(f"满足终止条件: 连续无数据次数={idle_scrolls}, 总尝试次数={total_attempts}")
                    break

            # 最终验证
            final_records = self._get_records()
            self.logger.info(f"最终加载 {len(final_records)} 条记录")

        except Exception as e:
            self.fail(f"滚动加载失败: {str(e)}")

    def _get_records(self):
        """获取记录"""
        return self.page.get_elements(".part-item")

    def _is_no_more_data_loaded(self):
        """检查是否显示"没有更多数据"提示（最终修复版）"""
        try:
            # 使用固定等待时间替代超时参数
            self.page.wait_for(0.5)
            elements = self.page.get_elements_by_xpath("//view[contains(text(), '没有更多数据了~')]")
            return len(elements) > 0
        except:
            return False