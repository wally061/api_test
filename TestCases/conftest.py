# -*- coding:utf-8 -*-
# @Date：2025/1/2 09:56
# @Author：wally

import pytest

from common.conf import conf
from common.handle_request import send_request
from common.log import log
from utils.gea_loging import gea_admin_loging, gea_app_login

environment: str = conf.get("services", "service")


@pytest.fixture(scope='session')
def logins_token(login_app_token: str) -> tuple[str, str]:
    """
    获取管理后台和APP的token

    Args:
        login_app_token: APP登录token

    Yields:
        tuple[str, str]: (admin_token, app_token) - 管理后台token和APP token
    """
    admin_token: str = conf.get(f"{environment}", "token")
    center_url = "/admin/system/user/profile"

    try:
        response = send_request("get", center_url, token=admin_token)
        if response.json()["code"] == "AUTH2001":
            log.info("管理后台token已过期，重新获取token")
            admin_token = gea_admin_loging()
            conf.save(f"{environment}", "token", admin_token)
            log.info(f"已更新管理后台token: {admin_token}")
    except Exception as e:
        log.error(f"获取管理后台token失败: {str(e)}")
        raise

    app_token: str = login_app_token
    yield admin_token, app_token


@pytest.fixture(scope='session')
def login_app_token() -> str:
    """
    获取APP登录token

    Yields:
        str: APP登录token
    """
    user_name: str = conf.get(f"{environment}", "app_user")

    try:
        token: str = gea_app_login(user_name)
        log.info(f"获取APP登录token成功: {token}")
        yield token
    except Exception as e:
        log.error(f"获取APP登录token失败: {str(e)}")
        raise


if __name__ == "__main__":
    pass
