# -*- coding:utf-8 -*-
# @Date：2024/12/31 17:22
# @Author：wally

import base64
import os
import sys
import requests
from typing import Tuple

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common.handle_request import send_request
from common.handle_path import capt_img_path


class CaptchaSolver:
    """验证码求解器类"""

    def __init__(self, api_username: str, api_password: str, api_url: str = "http://api.ttshitu.com/predict"):
        """
        初始化验证码求解器

        Args:
            api_username: 打码平台用户名
            api_password: 打码平台密码
            api_url: 打码平台API地址
        """
        self.api_username = api_username
        self.api_password = api_password
        self.api_url = api_url
        self.img_path = os.path.join(capt_img_path, "code_img.png")
        self.captcha_url = "/admin/captchaImage"

    def get_captcha(self) -> Tuple[str, str]:
        """
        获取验证码图片和UUID

        Returns:
            Tuple[str, str]: (uuid, image_path) - 验证码UUID和图片路径
        """
        try:
            response = send_request("GET", self.captcha_url)
            response_data = response.json()
            img = response_data["img"]
            uuid = response_data["uuid"]

            # 保存验证码图片
            img_data = base64.b64decode(img.encode('utf-8'))
            with open(self.img_path, 'wb') as f:
                f.write(img_data)

            return uuid, self.img_path
        except Exception as e:
            raise RuntimeError(f"获取验证码失败: {str(e)}")

    def solve_captcha(self, image_path: str, typeid: int = 11) -> str:
        """
        调用打码平台API识别验证码

        Args:
            image_path: 验证码图片路径
            typeid: 验证码类型ID

        Returns:
            str: 识别结果
        """
        try:
            with open(image_path, 'rb') as f:
                base64_data = base64.b64encode(f.read())
                b64 = base64_data.decode()

            data = {
                "username": self.api_username,
                "password": self.api_password,
                "typeid": typeid,
                "image": b64
            }

            response = send_request("post",self.api_url, data)
            response.raise_for_status()

            result = response.json()
            if result['success']:
                return result["data"]["result"]
            else:
                raise RuntimeError(f"打码平台返回错误: {result.get('message', '未知错误')}")
        except requests.RequestException as e:
            raise RuntimeError(f"请求打码平台失败: {str(e)}")
        except Exception as e:
            raise RuntimeError(f"识别验证码失败: {str(e)}")

    def get_solved_captcha(self, typeid: int = 11) -> Tuple[str, str]:
        """
        获取并识别验证码

        Args:
            typeid: 验证码类型ID

        Returns:
            Tuple[str, str]: (uuid, captcha_code) - 验证码UUID和识别结果
        """
        uuid, img_path = self.get_captcha()
        code = self.solve_captcha(img_path, typeid)
        return uuid, code


def get_capt_main():
    """主函数用于测试"""
    # 注意：实际使用时应从配置文件或环境变量读取这些信息
    solver = CaptchaSolver(api_username='wumz', api_password='Wmz1995')
    try:
        uuid, code = solver.get_solved_captcha()
        print(f"UUID: {uuid}, 验证码: {code}")
        return uuid,code
    except Exception as e:
        print(f"错误: {str(e)}")



if __name__ == '__main__':
    get_capt_main()
