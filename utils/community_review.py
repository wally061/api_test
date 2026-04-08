# -*- coding:utf-8 -*-
# @Date：2026/1/12 18:17
# @Author：wally


import pytest
from typing import Dict, List
from common.handle_db import MySQLDB
from common.handle_request import send_request
from utils.gea_loging import gea_app_login
from utils.rsa import ras_signature
from common.log import log
from common.conf import conf


@pytest.fixture(scope="module")
def admin_token() -> str:
    """
    获取管理员登录token，作用域为module，整个模块只获取一次

    Returns:
        str: 管理员登录token
    """
    log.info("正在获取管理员登录token...")
    test_phone = conf.get("test", "phone", default="15574528406")
    token = gea_app_login(test_phone)
    log.info(f"成功获取管理员登录token")
    return token


# @pytest.fixture(scope="module")
# def pending_applications() -> List[Dict[str, Any]]:
#     """
#     获取待审核的组织申请
#
#     Returns:
#         List[Dict[str, Any]]: 待审核申请列表
#     """
#     try:
#         log.info("正在查询待审核的组织申请...")
#         with MySQLDB() as db:
#             results = db.execute_query("SELECT id FROM `t_organization_apply` WHERE `status` =0")
#         log.info(f"成功获取 {len(results)} 条待审核申请")
#         return results
#     except Exception as e:
#         log.error(f"数据库操作异常: {str(e)}")
#         return []
#
#
# class TestJoinCommunity:
#
#     TEST_PHONE = conf.get("test", "phone", default="15574528406")
#
#     def test_join_community(self, pending_applications, admin_token):
#         """
#         测试审核组织申请功能
#
#         Args:
#             pending_applications (List[Dict[str, Any]]): 待审核的申请列表
#             admin_token (str): 管理员登录token（fixture注入）
#         """
#         log.info(f"开始批量审核组织申请，共 {len(pending_applications)} 条")
#
#         for application in pending_applications:
#             apply_id = application["id"]
#             log.info(f"开始测试审核申请ID: {apply_id}")
#
#             try:
#                 # 准备请求数据
#                 url = "/group/organization/action/reviewApplications"
#                 mode = "post"
#                 request_data = {
#                     "applyInfoId": apply_id,
#                     "organizationId": 933308068846657536,
#                     "reviewType": "PASS"
#                 }
#
#                 # 生成签名
#                 log.info(f"正在生成请求签名...")
#                 signature = ras_signature(url)
#
#                 # 准备请求头
#                 headers = {
#                     "signature": signature,  # 加密签名
#                     "deviceSystemVersion": "13",  # 设备系统版本号
#                     "deviceName": "INFINIX InfinixX6525",  # 设备名称
#                     "device": self.TEST_PHONE[:10],  # 使用手机号作为设备ID，更有辨识度
#                     "timeZone": "Asia / Shanghai",
#                     "appVersion": "1.0.0",
#                     "appDisplayName": "GEA",
#                     "way": "ANDROID",  # 注册渠道
#                     "language": "zh_TW"
#                 }
#
#                 # 发送请求
#                 log.info(f"正在发送审核请求...")
#                 response = send_request(mode, url, request_data, headers, token=admin_token)
#                 response_data = response.json()
#
#                 # 验证响应结果
#                 assert response.status_code == 200, f"请求失败，状态码: {response.status_code}"
#                 assert response_data.get("code") == "200", f"业务失败，响应: {response_data}"
#
#                 log.info(f"审核申请ID: {apply_id} 成功！响应: {response_data}")
#
#             except AssertionError as e:
#                 log.error(f"审核申请ID: {apply_id} 断言失败: {str(e)}")
#                 raise
#             except Exception as e:
#                 log.error(f"审核申请ID: {apply_id} 异常: {str(type(e).__name__)} - {str(e)}")
#                 raise
#
#         log.info(f"批量审核完成，共处理 {len(pending_applications)} 条申请")


try:
    with MySQLDB() as db:
        results = db.execute_query("SELECT id FROM `t_organization_apply` WHERE `status` =0")
except Exception as e:
    log.error(f"数据库操作异常: {str(e)}")


class TestJoinCommunity:
    @pytest.mark.parametrize("datas", results)
    def test_join_community(self, datas, admin_token):
        """
        测试审核组织申请功能

        Args:
            results (List[Dict[str, Any]]): 待审核的申请列表
            admin_token (str): 管理员登录token（fixture注入）
        """
        log.info(f"开始批量审核组织申请，共 {len(results)} 条")

        apply_id = datas["id"]
        log.info(f"开始测试审核申请ID: {apply_id}")
        # 准备请求数据
        url = "/group/organization/action/reviewApplications"
        mode = "post"
        request_data = {
            "applyInfoId": apply_id,
            "organizationId": 933308068846657536,
            "reviewType": "PASS"
        }

        # 生成签名
        log.info(f"正在生成请求签名...")
        signature = ras_signature(url)

        # 准备请求头
        headers = {
            "signature": signature,  # 加密签名
            "deviceSystemVersion": "13",  # 设备系统版本号
            "deviceName": "INFINIX InfinixX6525",  # 设备名称
            "device": admin_token[:10],  # 使用手机号作为设备ID，更有辨识度
            "timeZone": "Asia / Shanghai",
            "appVersion": "1.0.0",
            "appDisplayName": "GEA",
            "way": "ANDROID",  # 注册渠道
            "language": "zh_TW"
        }

        # 发送请求
        log.info(f"正在发送审核请求...")
        response = send_request(mode, url, request_data, headers, token=admin_token)
        response_data = response.json()

        # 验证响应结果
        assert response.status_code == 200, f"请求失败，状态码: {response.status_code}"
        assert response_data.get("code") == "200", f"业务失败，响应: {response_data}"

        log.info(f"审核申请ID: {apply_id} 成功！响应: {response_data}")
