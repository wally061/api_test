# -*- coding:utf-8 -*-
# @Date：2026/1/12 16:12
# @Author：wally


from utils.gea_loging import gea_app_login
from utils.rsa import ras_signature
from common.handle_request import send_request
import pytest
from common.log import log
from common.conf import conf

environment = conf.get("services", "service")

# 查询当天KYC的手机号
one_data_kyc_phone = "SELECT a.phone FROM `t_user` AS a WHERE a.phone IS NOT NULL AND a.id IN (SELECT b.user_id FROM `t_kyc_header` AS b WHERE b.success_chain_time BETWEEN UNIX_TIMESTAMP(CURRENT_DATE()) * 1000 AND (UNIX_TIMESTAMP(DATE_ADD(CURRENT_DATE(), INTERVAL 1 DAY)) - 1) * 1000)"
# 查询指定时间后KYC的手机号
set_time_kyc_phone = "SELECT a.phone FROM `t_user` AS a WHERE a.phone IS NOT NULL AND a.id IN (SELECT b.user_id FROM `t_kyc_header` AS b WHERE b.success_chain_time > (UNIX_TIMESTAMP('2026-01-20 17:35:00') * 1000))"

# @pytest.fixture(scope="module")
# def get_accounts():
#     """
#     测试账户fixture，用于生成测试账户数据
#     """
#     try:
#         log.info("正在查询待审核的组织申请...")
#         with MySQLDB() as db:
#             results = db.execute_query("SELECT a.phone FROM `t_user` AS a WHERE a.phone IS NOT NULL AND a.id IN (SELECT b.user_id FROM `t_kyc_header` AS b WHERE b.success_chain_time BETWEEN UNIX_TIMESTAMP(CURRENT_DATE()) * 1000 AND (UNIX_TIMESTAMP(DATE_ADD(CURRENT_DATE(), INTERVAL 1 DAY)) - 1) * 1000)")
#         log.info(f"成功获取 {len(results)} 条待审核申请")
#         return results
#     except Exception as e:
#         log.error(f"数据库操作异常: {str(e)}")
#         return []


# class TestJoinCommunity:
#
#     def test_join_community(self, test_accounts):
#         """
#         测试加入社区功能
#         """
#         for phones in test_accounts:
#             phone = phones["phone"]
#             log.info(f"开始测试手机 {phone} 加入社区")
#
#             try:
#                 # 登录获取token
#                 log.info(f"正在为手机 {phone} 获取登录token...")
#                 token = gea_app_login(phone)
#                 log.info(f"成功获取手机 {phone} 的登录token")
#
#                 # 准备请求数据
#                 url = "/group/organization/action/applyJoinOrganization"
#                 mode = "post"
#                 data = {
#                     "content": "123123",
#                     "organizationId": 933308068846657536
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
#                     "device": phone[:10],  # 使用手机号作为设备ID，更有辨识度
#                     "timeZone": "Asia / Shanghai",
#                     "appVersion": "1.0.0",
#                     "appDisplayName": "GEA",
#                     "way": "ANDROID",  # 注册渠道
#                     "language": "zh_TW"
#                 }
#
#                 # 发送请求
#                 log.info(f"正在发送加入社区请求...")
#                 response = send_request(mode, url, data, headers, token=token)
#                 response_data = response.json()
#
#                 # 验证响应结果
#                 assert response.status_code == 200, f"请求失败，状态码: {response.status_code}"
#                 assert response_data.get("code") == "200", f"业务失败，响应: {response_data}"
#
#                 log.info(f"手机 {phone} 加入社区测试成功！响应: {response_data}")
#
#             except AssertionError as e:
#                 log.error(f"手机 {phone} 加入社区测试断言失败: {str(e)}")
#             except Exception as e:
#                 log.error(f"手机 {phone} 加入社区测试异常: {str(type(e).__name__)} - {str(e)}")

# try:
#     with MySQLDB() as db:
#         results = db.execute_query(set_time_kyc_phone)
# except Exception as e:
#     log.error(f"数据库操作异常: {str(e)}")
results = [{"phone": "13578170426"}]


class TestJoinCommunity:

    @pytest.mark.parametrize("phones", results)
    def test_join_community(self, phones):
        assert len(results) > 0, f"未获取到KYC认证账号，跳过测试"
        log.info(f"成功获取 {len(results)} 条KYC认证账号")
        login_phone = phones["phone"]
        log.info(f"开始测试手机 {login_phone} 加入社区")

        log.info(f"正在为手机 {login_phone} 获取登录token...")
        token = gea_app_login(login_phone)
        log.info(f"成功获取手机 {login_phone} 的登录token")
        url = "/group/organization/action/applyJoinOrganization"
        mode = "post"
        data = {
            "content": "123123",
            "organizationId": 937021148207300609
        }

        # 生成签名
        log.info(f"正在生成请求签名...")
        signature = ras_signature(url)

        # 准备请求头
        headers = {
            "signature": signature,  # 加密签名
            "deviceSystemVersion": "13",  # 设备系统版本号
            "deviceName": "INFINIX InfinixX6525",  # 设备名称
            "device": login_phone[:10],  # 使用手机号作为设备ID，更有辨识度
            "timeZone": "Asia / Shanghai",
            "appVersion": "1.0.0",
            "appDisplayName": "GEA",
            "way": "ANDROID",  # 注册渠道
            "language": "zh_TW"
        }

        # 发送请求
        log.info(f"正在发送加入社区请求...")
        response = send_request(mode, url, data, headers, token=token)
        response_data = response.json()

        # 验证响应结果
        assert response.status_code == 200, f"请求失败，状态码: {response.status_code}"
        assert response_data.get("code") == "200", f"业务失败，响应: {response_data}"

        log.info(f"手机 {login_phone} 加入社区测试成功！响应: {response_data}")
