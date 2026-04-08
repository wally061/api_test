# -*- coding:utf-8 -*-
# @Date：2025/9/30 10:32
# @Author：wally
"""
测试数据生成工具

功能：
- 生成随机手机号
- 生成随机身份证号
- 生成随机邮箱地址

使用说明：
1. 直接调用相应的函数生成测试数据
2. 支持自定义邮箱域名
"""

import time
import random
import string
from typing import Optional

from faker import Faker
from common.log import log

# 初始化Faker实例
fake = Faker("zh_CN")

# 常用邮箱域名列表
COMMON_DOMAINS = [
    'gmail.com', 'yahoo.com', 'outlook.com',
    'hotmail.com', 'icloud.com', 'protonmail.com'
]


def generate_phone() -> str:
    """
    生成随机中国大陆手机号0

    Returns:
        str: 随机生成的手机号
    """
    phone = fake.phone_number()
    log.debug(f"生成随机手机号: {phone}")
    return phone


def generate_email(domain: Optional[str] = None) -> str:
    """
    生成随机邮箱地址

    Args:
        domain (str, optional): 自定义邮箱域名，默认随机选择常用域名

    Returns:
        str: 随机生成的邮箱地址
    """
    email_front = "w"
    email_number = int(time.time())
    random_suffix = ''.join(random.choices(string.ascii_lowercase, k=2))

    # 如果没有提供域名，从常用域名中随机选择
    domain = domain or random.choice(COMMON_DOMAINS)

    email = f"{email_front}{random_suffix}{email_number}@{domain}"
    log.debug(f"生成随机邮箱: {email}")
    return email


def generate_idcard() -> str:
    """
    生成随机中国大陆身份证号（18-60岁）

    Returns:
        str: 随机生成的身份证号
    """
    id_card = fake.ssn(min_age=18, max_age=60)
    log.debug(f"生成随机身份证号: {id_card}")
    return id_card


if __name__ == "__main__":
    """
    主程序入口，用于测试生成的数据
    """
    log.info("开始生成测试数据")

    # 生成并打印测试数据
    phone = generate_phone()
    idcard = generate_idcard()
    email = generate_email()

    print(f"手机号: {phone}")
    print(f"身份证号: {idcard}")
    print(f"邮箱: {email}")

    log.info("测试数据生成完成")
