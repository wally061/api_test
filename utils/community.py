# -*- coding:utf-8 -*-
# @Date：2025/10/10 11:00
# @Author：wally
"""
随机中文生成与社区创建工具

功能：
- 生成随机中文字符串
- 使用随机中文名称创建社区

使用说明：
1. 确保已配置正确的app_token
2. 运行脚本自动创建社区
"""

import random
from typing import List, Dict, Any
from common.handle_request import send_request
from common.conf import conf
from common.log import log

# 配置常量
CHINESE_START = 0x4e00  # 常用汉字Unicode起始位置
CHINESE_END = 0x9fa5  # 常用汉字Unicode结束位置

# 应用请求头配置
APP_HEADERS = {
    'signature': 'rSBVvbU0kPiFk3IMNGUneVhLgMjKnZAOLNbeyz5MuAncm48Lafq7ri7IyRqapElMXgLGixJ7Lnu5oJ7uJyK6El1558si7Ur7cFvjMU7GYxkzzI2Y79MLaiVtjuR6UiYnm80JIcf28bBtnDxyl5CQDKDGkof/97dq6l7J/D+wb/QLNpfif0/rRyd90bi8p5EIvoqUtDYYSDC2GWW1FwrOVpK4CudB0DvnSYQiAuMBWfoYHFHeMoRNdY7Ql9N/H3pNeA9d2/oDWhCLYQ32EovxRVpYzjEvCLWdJP9XnK0IeQ+imKr/vuje/WRlfaI/lqW1Gc/dY4dQ3PgFbkLmQcHKyw==',
    'deviceSystemVersion': '13',
    'deviceName': 'INFINIX InfinixX6525',
    'device': '13777215770',
    'timeZone': 'Asia / Shanghai',
    'appVersion': '1.0.0',
    'appDisplayName': 'GEA',
    'way': 'ANDROID',
    'language': 'zh_TW'
}


def generate_random_chinese(count: int = 1, min_len: int = 1, max_len: int = 10) -> List[str]:
    """
    生成随机中文字符串

    Args:
        count (int): 生成数量，默认为1
        min_len (int): 最小字数，默认为5
        max_len (int): 最大字数，默认为10

    Returns:
        List[str]: 随机中文列表
    """
    # 生成常用汉字列表
    chinese_chars = [chr(i) for i in range(CHINESE_START, CHINESE_END + 1)]

    # 生成随机中文
    result = []
    for _ in range(count):
        length = random.randint(min_len, max_len)
        random_chinese = ''.join(random.choices(chinese_chars, k=length))
        result.append(random_chinese)

    log.debug(f"生成随机中文: {result}")
    return result


def create_community(token: str) -> Dict[str, Any]:
    """
    使用随机中文名称创建社区

    Args:
        token (str): 认证令牌

    Returns:
        Dict[str, Any]: API响应数据

    Raises:
        Exception: API调用失败时
    """
    try:
        # 生成随机社区名称
        community_names = generate_random_chinese(count=1, min_len=5, max_len=10)
        community_name = community_names[0]
        log.info(f"创建社区，名称: 'dev官方社区1'+{community_name}")

        # 发送创建社区请求
        url = "/group/organization/action/createTeam"
        data = {"teamName": "dev官方社区1"+community_name}

        log.debug(f"发送创建社区请求: {url}, 数据: {data}")
        response = send_request("post", url, data, APP_HEADERS, token=token)

        response_data = response.json()
        log.info(f"创建社区成功，响应: {response_data}")
        return response_data

    except Exception as e:
        log.error(f"创建社区失败: {e}")
        raise


def main() -> None:
    """
    主程序入口

    从配置中获取token，创建社区
    """
    try:
        # 获取配置
        environment = conf.get("services", "service")
        log.info(f"当前环境: {environment}")

        app_token = conf.get(f"{environment}", "app_token")
        if not app_token:
            log.error("未找到app_token配置")
            return

        log.debug(f"使用token: {app_token[:10]}...")

        # 创建社区
        create_community(app_token)

    except Exception as e:
        log.error(f"程序执行失败: {e}")


if __name__ == "__main__":
    main()
