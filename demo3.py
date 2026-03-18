import minium
from minium import Callback
import random
import string
import unittest


class UserInfoEditTest(minium.MiniTest):
    def setUp(self):
        """测试前准备"""
        self.app.redirect_to("/page/update_info/update_info")
        self.page.wait_for(2)  # 等待页面加载

        # 随机生成测试数据
        self.test_nickname = self._generate_random_nickname()
        self.test_gender = self._generate_random_gender()
        self.test_age = self._generate_random_age()

        self.logger.info(f"测试数据: 昵称={self.test_nickname}, 性别={self.test_gender}, 年龄={self.test_age}")

    def _generate_random_nickname(self):
        """生成1-8个字符的随机昵称"""
        length = random.randint(1, 8)
        return ''.join(random.choices(string.ascii_letters + string.digits, k=length))

    def _generate_random_gender(self):
        """随机选择性别"""
        return random.choice(["男", "女"])

    def _generate_random_age(self):
        """生成1-100之间的随机年龄"""
        return str(random.randint(1, 100))

    def test_edit_user_info(self):
        """测试编辑用户信息全流程"""
        self._change_nickname(self.test_nickname)
        self._select_gender(self.test_gender)
        self._select_age(self.test_age)
        self._submit_form()
        self._verify_changes()

    def _change_nickname(self, new_nickname):
        """修改昵称"""
        input_el = self.page.get_element(".input")

        # 清空并输入新昵称
        current_value = input_el.attribute("value")[0]
        for _ in range(len(current_value)):
            input_el.input("\b")

        input_el.input(new_nickname)
        self.page.wait_for(1)

        # 验证输入
        final_value = input_el.attribute("value")[0]
        self.assertEqual(final_value, new_nickname, "昵称修改失败")

    def _select_gender(self, gender):
        """选择性别"""
        gender_mapping = {"男": 0, "女": 1}
        gender_value = gender_mapping.get(gender, 0)
        callback = Callback()

        self.app.hook_current_page_method("onGenderChange", callback.callback)

        gender_picker = self.page.get_element(".form-item:nth-child(3) .picker")
        gender_picker.click()
        self.page.wait_for(1)
        gender_picker.pick(gender_value)

        self.assertTrue(callback.wait_called(timeout=5), "性别选择回调未触发")

        selected_text = self.page.get_element(".form-item:nth-child(3) .picker-text").text
        self.assertEqual(selected_text, gender, "性别选择失败")

    def _select_age(self, age):
        """选择年龄"""
        age_value = int(age) - 1
        callback = Callback()

        self.app.hook_current_page_method("onAgeChange", callback.callback)

        age_picker = self.page.get_element(".form-item:nth-child(4) .picker")
        age_picker.click()
        self.page.wait_for(1)
        age_picker.pick(age_value)

        self.assertTrue(callback.wait_called(timeout=5), "年龄选择回调未触发")

        selected_text = self.page.get_element(".form-item:nth-child(4) .picker-text").text
        self.assertEqual(selected_text, f"{age}岁", "年龄选择失败")

    def _submit_form(self):
        """提交表单"""
        callback = Callback()
        self.app.hook_current_page_method("submitForm", callback.callback)

        submit_btn = self.page.get_element(".submit-btn")
        submit_btn.click()
        self.page.wait_for(1)

        self.assertTrue(callback.wait_called(timeout=5), "提交表单回调未触发")

        # 处理可能的弹窗
        self._handle_modal()

        # 使用switch_tab切换到tabBar页面
        self.app.switch_tab("/page/my/my")
        self.page.wait_for(3)  # 等待tabBar页面加载

    def _handle_modal(self):
        """处理可能出现的弹窗"""
        try:
            # 使用wait_data_contains等待弹窗
            modal = self.page.wait_data_contains("wx-modal", max_timeout=3)
            confirm_btn = modal.get_element(".confirm")
            confirm_btn.click()
            self.page.wait_for(2)
        except:
            pass

    def _verify_changes(self):
        """验证修改结果"""
        # 从tabBar页面进入用户信息页
        self.app.redirect_to("/page/update_info/update_info")
        self.page.wait_for(2)

        # 验证所有修改
        nickname = self.page.get_element(".input").attribute("value")[0]
        gender = self.page.get_element(".form-item:nth-child(3) .picker-text").text
        age = self.page.get_element(".form-item:nth-child(4) .picker-text").text

        self.assertEqual(nickname, self.test_nickname, "昵称未保存")
        self.assertEqual(gender, self.test_gender, "性别未保存")
        self.assertEqual(age, f"{self.test_age}岁", "年龄未保存")

        self.logger.info("所有修改验证成功")


# 创建测试套件并运行多次
def run_test_suite():
    suite = unittest.TestSuite()

    # 添加5次相同的测试用例
    for i in range(5):
        suite.addTest(UserInfoEditTest("test_edit_user_info"))

    # 运行测试
    runner = unittest.TextTestRunner()
    runner.run(suite)


if __name__ == "__main__":
    run_test_suite()