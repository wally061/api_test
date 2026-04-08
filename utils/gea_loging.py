# -*- coding:utf-8 -*-
# @Date：2025/9/26 16:33
# @Author：wally
"""
GEA系统登录工具

功能：
- 管理员登录获取token
- 应用用户登录获取token

使用说明：
1. 确保已配置正确的环境
2. 运行相应的登录函数获取token
"""


from jsonpath import jsonpath

from common.handle_request import send_request
from utils.capt import get_capt_main
from utils.rsa import ras_signature
from common.conf import conf
from common.log import log

import time

# 获取配置
environment = conf.get("services", "service")
log.info(f"当前登录环境: {environment}")


def gea_admin_loging() -> str:
    """
    GEA管理员登录，获取认证token

    Returns:
        str: 管理员认证token

    Raises:
        Exception: 登录失败时
    """
    try:
        uuid, code = get_capt_main()
        # 第一步：基础登录
        login_url = "/admin/login"
        mode = "POST"
        login_data = {
            "username": "wally",
            "password": "aa123456",
            "code": f"{code}",
            "uuid": f"{uuid}"
        }

        log.info("执行管理员基础登录")
        response = send_request(mode, login_url, login_data)
        response_data = response.json()

        # 提取登录信息
        time_data = jsonpath(response_data, "$..time")[0]
        enc = jsonpath(response_data, "$..enc")[0]

        # 第二步：谷歌验证码登录
        google_login_url = "/admin/googleLogin"
        google_data = {
            "enc": f"{enc}",
            "time": f"{time_data}",
            "googleCode": 123456
        }

        log.info("执行管理员谷歌验证码登录")
        response = send_request(mode, google_login_url, google_data)
        token = jsonpath(response.json(), "$..result")[0]

        log.info("管理员登录成功")
        log.debug(f"获取到登录token: f{token}")
        return token

    except Exception as e:
        log.error(f"管理员登录失败: {e}")
        raise


def gea_app_login(account: str, password: str = "8a6f2805b4515ac12058e79e66539be9", phone_code: str = "86") -> str:
    """
    GEA应用用户登录，获取认证token

    Args:
        account (str): 登录账号
        password (str): 密码，默认用加密后的"aa123456"
        phone_code (str): 手机号登录时的国家区号，默认为"86"

    Returns:
        str: 应用用户认证token

    Raises:
        Exception: 登录失败时
    """
    try:
        login_url = "/user/login/account"
        mode = "post"

        # 生成签名
        signature = ras_signature(login_url)
        log.debug(f"生成登录签名: {signature[:10]}...")

        # 准备登录数据，简化captchaVerifyParam字段
        login_data = {
            "account": account,
            "captchaVerifyParam": "{\"sceneId\":\"69po02zr\",\"certifyId\":\"VaiMzBp19k\"}",
            "password": password,
            "phoneCode": phone_code,
            "sceneId": "69po02zr"
        }
        if "@" in account:
            login_data.pop("phoneCode")
        # 生成设备标识
        time_array = str(time.time()).replace('.', '')[:13]
        device = f"{account}{time_array}"

        # 准备请求头
        headers = {
            "signature": signature,
            "deviceSystemVersion": "13",
            "deviceName": "INFINIX InfinixX6525",
            "device": device,
            "timeZone": "Asia / Shanghai",
            "appVersion": "1.0.0",
            "appDisplayName": "GEA",
            "way": "ANDROID",
            "language": "zh_TW"
        }

        log.info(f"执行应用用户登录，账号: {account}")
        response = send_request(mode, login_url, login_data, headers)
        response_data = response.json()

        # 提取token
        token = response_data['data']['token']
        log.debug(f"获取到应用用户token: {token[:10]}...")

        # 保存headers配置
        conf.set(f"{environment}", "app_headers", str(headers))
        log.info(f"保存应用headers配置到{environment}环境")

        log.info(f"应用用户{account}登录成功")
        return token

    except Exception as e:
        log.error(f"应用用户{account}获取token失败: {e}")
        raise


if __name__ == "__main__":
    """
    主程序入口
    """
    try:
        # 测试应用用户登录
        app_token = gea_app_login("15574528406")
        log.info(f"应用用户登录成功，token: {app_token}")

        # 测试管理员登录
        # admin_token = gea_admin_loging()
        # log.info(f"管理员登录成功，token: {admin_token[:10]}...")

    except Exception as e:
        log.error(f"登录测试失败: {e}")
        exit(1)
