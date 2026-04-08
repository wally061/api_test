# -*- coding:utf-8 -*-
# @Date：2025/10/14 16:49
# @Author：wally
"""
账户余额查询与Excel更新工具

功能：
- 从Excel中读取地址列表
- 调用区块链浏览器API查询每个地址的余额
- 更新Excel中的余额数据

使用说明：
1. 确保Excel文件包含"address"列
2. 运行脚本自动更新余额数据
"""

from decimal import Decimal
from typing import  Tuple
from common.handle_request import send_request
from common.execl  import ExcelDataProcessor
from common.log import log

# 配置常量
API_BASE_URL = "https://auth-explorer-uat.geauat.work"
API_ENDPOINT = "/api/account/detail"
MULTIPLE = Decimal("100000000")  # 余额转换倍数

# API请求头
HEADERS = {
  'accept': 'application/json, text/plain, */*',
  'accept-language': 'zh-CN,zh;q=0.9',
  'authorization': 'eyJTaWduIjoiNDgwZWE5OWQzZTI1MWQyNmE4NDFhYzc1MmRmZTRiMzgiLCJUaW1lc3RhbXAiOiIxNzY3NTA3MTAzIn0=',
  'origin': 'https://browser.geauat.work',
  'priority': 'u=1, i',
  'referer': 'https://browser.geauat.work/',
  'sec-ch-ua': '"Google Chrome";v="143", "Chromium";v="143", "Not A(Brand";v="24"',
  'sec-ch-ua-mobile': '?0',
  'sec-ch-ua-platform': '"Windows"',
  'sec-fetch-dest': 'empty',
  'sec-fetch-mode': 'cors',
  'sec-fetch-site': 'same-site',
  'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36'
}


def check_account(address: str) -> Tuple[Decimal, Decimal, Decimal, Decimal]:
    """
    调用区块链浏览器API查询地址余额

    Args:
        address (str): 区块链地址

    Returns:
        Tuple[Decimal, Decimal, Decimal, Decimal]: (gea, ags, agd, age) 各币种余额

    Raises:
        requests.RequestException: API请求失败时
        KeyError: API响应格式不符合预期时
        ValueError: 响应数据无法转换为Decimal时
    """
    try:
        # 构建请求URL
        url = f"{API_BASE_URL}{API_ENDPOINT}?address={address}"
        log.info(f"查询地址余额: {address}")

        # 发送API请求
        response = send_request(
            request_mode="GET",
            request_url=url,
            request_headers=HEADERS
        )

        # 解析响应数据
        response_data = response.json()

        # 转换余额数据
        gea = Decimal(response_data["UgeaAmount"]) / MULTIPLE
        delegate_count = response_data["delegateCount"]
        ags = Decimal(delegate_count["agsAmount"]) / MULTIPLE
        agd = Decimal(delegate_count["agdAmount"]) / MULTIPLE
        age = Decimal(delegate_count["ageAmount"]) / MULTIPLE

        log.debug(f"地址 {address} 余额: GEA={gea}, AGS={ags}, AGD={agd}, AGE={age}")
        return gea, ags, agd, age

    except Exception as e:
        log.error(f"查询地址 {address} 余额失败: {e}")
        raise


def update_account_balances(environment: str = "DEV") -> int:
    """
    更新Excel中所有地址的余额数据

    Args:
        environment (str): 环境标识，用于选择Excel数据源，默认为"DEV"

    Returns:
        int: 成功更新的地址数量

    Raises:
        Exception: Excel操作或API调用失败时
    """
    updated_count = 0
    processor = ExcelDataProcessor()

    try:
        # 读取Excel数据
        log.info(f"从Excel读取{environment}环境的地址数据")
        address_data = processor.read_data(environment)
        log.info(f"共读取到 {len(address_data)} 条地址数据")

        # 遍历地址数据
        for row in address_data:
            address = row.get("address")
            if not address:
                log.warning(f"跳过缺少地址的行: {row}")
                continue

            try:
                # 查询余额
                gea, ags, agd, age = check_account(address)

                # 准备更新数据
                update_data = {
                    "gea": str(gea),
                    "ags": str(ags),
                    "agd": str(agd),
                    "age": str(age)
                }

                # 合并更新操作，减少IO
                processor.modify_data(environment, "address", address, update_data)
                log.info(f"地址：{address} 更新余额成功")
                updated_count += 1

            except Exception as e:
                log.error(f"处理地址 {address} 失败: {e}")
                continue

        log.info(f"余额更新完成，成功更新 {updated_count} 个地址")
        return updated_count

    except Exception as e:
        log.error(f"更新余额失败: {e}")
        raise


if __name__ == "__main__":
    """
    主程序入口
    """
    try:
        update_account_balances("TEST")
    except Exception as e:
        log.error(f"程序执行失败: {e}")
        exit(1)
