# -*- coding:utf-8 -*-
# @Date：2025/10/10 09:24
# @Author：wally
"""
KYC状态检查与Excel更新工具

功能：
- 从Excel中读取待审核的KYC数据
- 调用API查询每个用户的KYC状态
- 更新Excel中状态为"CHAIN_SUCCESS"的数据为"上链成功"

使用说明：
1. 确保Excel文件包含"user_id"和"status"列
2. 运行脚本自动检查和更新KYC状态
"""

from typing import Dict, Any
from jsonpath import jsonpath

from common.conf import conf
from common.execl import ExcelDataProcessor
from common.handle_request import send_request
from common.log import log

# 获取配置
environment = conf.get("services", "service")
admin_token = conf.get(f"{environment}", "token")
admin_headers = conf.get(f"{environment}", "admin_headers")
log.info(f"当前环境: {environment}")


def check_kyc_status(user_id: str) -> Dict[str, Any]:
    """
    调用API检查用户的KYC状态

    Args:
        user_id (str): 用户ID

    Returns:
        Dict[str, Any]: API响应数据

    Raises:
        requests.RequestException: API请求失败时
        Exception: 其他错误
    """
    try:
        url = f"/admin/kyc/user/{user_id}"
        log.info(f"查询用户{user_id}的KYC状态")
        response = send_request("GET", url, admin_headers, token=admin_token)
        response_data = response.json()
        log.debug(f"用户{user_id}的KYC状态响应: {response_data}")
        return response_data
    except Exception as e:
        log.error(f"查询用户{user_id}的KYC状态失败: {e}")
        raise


def update_kyc_statuses(environment: str = "DEV") -> int:
    """
    更新Excel中的KYC状态

    Args:
        environment (str): 环境标识，默认为"DEV"

    Returns:
        int: 成功更新的记录数量

    Raises:
        Exception: Excel操作或API调用失败时
    """
    updated_count = 0
    processor = ExcelDataProcessor()

    try:
        # 读取待审核的KYC数据
        log.info(f"从Excel读取{environment}环境下状态为WAIT_AUDIT的数据")
        kyc_data = processor.read_data(environment, filter_column="status", filter_value="WAIT_AUDIT")
        log.info(f"共读取到 {len(kyc_data)} 条待审核数据")

        # 遍历数据
        for row in kyc_data:
            user_id = row.get("user_id")
            if not user_id:
                log.warning(f"跳过缺少user_id的行: {row}")
                continue

            try:
                # 查询KYC状态
                kyc_response = check_kyc_status(user_id)

                # 提取状态信息
                status_list = jsonpath(kyc_response, "$..status")
                if not status_list:
                    log.warning(f"未找到用户{user_id}的状态信息")
                    continue

                status = status_list[0]
                log.info(f"用户{user_id}的KYC状态: {status}")

                # 更新状态为上链成功
                if status == "CHAIN_SUCCESS":
                    update_data = {"status": "上链成功"}
                    processor.modify_data(environment, "user_id", user_id, update_data)
                    log.info(f"成功将用户{user_id}的状态更新为'上链成功'")
                    updated_count += 1
                else:
                    log.debug(f"用户{user_id}的状态为{status}，无需更新")

            except Exception as e:
                log.error(f"处理用户{user_id}时出错: {e}")
                continue

        log.info(f"KYC状态更新完成，共成功更新 {updated_count} 条记录")
        return updated_count

    except Exception as e:
        log.error(f"更新KYC状态失败: {e}")
        raise


if __name__ == "__main__":
    """
    主程序入口
    """
    try:
        update_kyc_statuses(environment)
    except Exception as e:
        log.error(f"程序执行失败: {e}")
        exit(1)
