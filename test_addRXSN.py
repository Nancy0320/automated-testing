import random
import minium
from ddt import data
import time

# 车辆信息配置 - 只保留存在的选项
MODEL = ["电动自行车"]  # 确保存在的车型
BRAND = ["永久", "凤凰"]  # 确保存在的品牌
TYPE = ["型号1", "型号2"]  # 确保存在的型号
DEVICE_NUMBER = "924010604"


@minium.ddt_class
class AddVehicleNumberTest(minium.MiniTest):
    @data(*range(1))
    def test_add(self, test_num):
        """添加车辆编号并解绑车辆"""
        try:
            self.logger.info(f"开始第 {test_num + 1} 次测试")

            # 1. 绑定设备流程
            self._bind_device()

            # 2. 选择车辆信息
            self._select_vehicle_info()

            # 3. 解绑车辆流程
            self._unbind_vehicle()

            self.logger.info(f"成功完成第 {test_num + 1} 次测试")

        except Exception as e:
            self.logger.error(f"测试失败: {str(e)}")
            self.capture("error_screenshot.png")
            raise

    def _click_element(self, selector, element_name, text=None):
        """点击元素，支持文本匹配"""
        # 等待元素出现
        self.page.wait_for(selector, max_timeout=10)

        elements = self.page.get_elements(selector)
        for element in elements:
            element.click()
            time.sleep(1)  # 操作后等待
            return element
            # # 如果指定了文本，检查是否匹配
            # if text is None or text in element.inner_text:
            #     if not element.is_visible():
            #         self.page.scroll_to(element)
            #         time.sleep(0.5)
            #     element.click()
            #     time.sleep(1)  # 操作后等待
            #     return element

        # 如果找不到元素，尝试刷新页面
        # self.logger.warning("元素未找到，刷新页面重试")
        # self.page.r()
        # time.sleep(2)

        # 再次尝试查找
        elements = self.page.get_elements(selector)
        for element in elements:
            if text is None or text in element.inner_text:
                element.click()
                time.sleep(1)
                return element

        raise Exception(f"未找到{element_name}")

    def _bind_device(self):
        """绑定设备流程"""
        self.logger.info("绑定设备")

        # 点击绑定按钮
        self._click_element(".bind_device", "绑定设备按钮", "绑定设备充电")
        time.sleep(1)

        # 输入设备编号
        input_ele = self.page.get_element("input.input_text")
        input_ele.input(DEVICE_NUMBER)
        time.sleep(0.5)

        # 确认添加
        self._click_element(".bind-btn", "确认添加按钮", "确认添加")
        time.sleep(2)  # 等待绑定完成

    def _select_vehicle_info(self):
        """选择车辆信息"""
        self.logger.info("选择车辆信息")
        time.sleep(1)  # 等待页面加载

        # 随机选择车辆信息
        model = random.choice(MODEL)
        brand = random.choice(BRAND)
        vehicle_type = random.choice(TYPE)

        # 选择车型
        self._click_element("view", "车辆类型", model)
        time.sleep(0.5)

        # 选择品牌
        self._click_element("view", "车辆品牌", brand)
        time.sleep(0.5)

        # 选择型号
        self._click_element("view", "车辆型号", vehicle_type)
        time.sleep(0.5)

        # 确认添加
        self._click_element(".confirm_btn", "确定添加按钮", "确定添加")
        time.sleep(2)  # 等待信息保存

    def _unbind_vehicle(self):
        """解绑车辆流程"""
        self.logger.info("解绑车辆")
        time.sleep(1)  # 等待页面加载

        # 查看详情
        self._click_element(".slide5", "查看详情按钮", "查看详情")
        time.sleep(1)

        # 解绑车辆
        self._click_element(".unbind_btn", "解绑按钮", "我要解绑")
        time.sleep(1)

        # 确认解绑
        self._click_element(".unbind2", "确认解绑按钮", "确定")
        time.sleep(2)  # 等待解绑完成