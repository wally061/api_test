# -*- coding:utf-8 -*-
# @Date：2025/9/26 16:48
# @Author：wally
"""
RSA签名工具

该模块提供RSA签名相关功能，包括场景ID签名和图片文件签名。
主要用于生成API请求所需的RSA签名，支持自定义公钥和默认公钥。
"""

import base64
import hashlib
import os
from typing import Optional
from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_v1_5
import time
from common.log import log

# 默认RSA公钥常量
DEFAULT_RSA_PUBLIC_KEY = "MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAyHvBEUWt2KXoyZIhbgUl1rwaLgwLuTL9F53WlasyLehij8NniMMmr8WzIuE/CA1NVGmxtnapvOTFABsNKsgD4AGotYAbtxcSmBDKrgY5ElDvSfIPLS6lBPefQxVHpI2S+xQDS67bXJiDD1LBF114wQduWt/TGc4w6rZvhQSLVnRZjSsDNubxXlGUkTWPglkJeh9eGmwd0F3cyWPBNfFLXDx9APyxcrMJzslrBlHJbVFMr4Lk9J2CYtEFfxWB03KU/IK3ar84qdMckfVbvjAeDEyqAyqMVI7ebwRHQ7vkETDAGf/wEv7wHhcsofb01D7Y59QFM8KaCSm2Ga5zWqUSlwIDAQAB"
IMAGE_SIGN_RSA_KEY = "MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAqx/fGCagCF+LIjXBLJ1a4RVixIItKVOn/wH9zWMFWv5LWlEagAMM8a3YpfpzNjrJ7GYCfwW1l9yvHaHfORZXL/y6EGTWh00XHfZqzu5SLWKd0CqnF2O8jfJPlZLcTQCQSR9GgPlAjq7JwzaPeyJvPcuJaHyQIit6fNQj21ceP7uE67RNT5A4/YSbkEVEOvqA1OsJwvM5YCvUG4P9btA0+9rBfQA+fH5l/Y17l0XWMKBTBezb/j/kkRwwsInxp79PlcgnrhHEpxT+cWovOtqPVzh/JnXSx178aAJl97NKB2thx/Xc519uFl5fyq55M3ASZyNBzfBjnc+OJxisS1M4XwIDAQAB"


def format_public_key(public_key_pem: str) -> str:
    """
    格式化公钥为PEM格式

    Args:
        public_key_pem: 原始公钥字符串

    Returns:
        格式化后的PEM格式公钥
    """
    # 移除换行符并添加PEM格式头尾
    public_key_pem = public_key_pem.replace("\n", "")
    return "-----BEGIN PUBLIC KEY-----\n" + public_key_pem + "\n-----END PUBLIC KEY-----"


def ras_signature(scene_id: str, public_key_pem: Optional[str] = None, sign_type: Optional[bool] = None) -> str:
    """
    生成场景ID的RSA签名

    Args:
        scene_id: 场景ID，用于生成签名的标识
        public_key_pem: RSA公钥，可选，默认使用内置公钥
        sign_type: 签名类型标记，可选，影响签名文本格式

    Returns:
        生成的RSA签名字符串

    Examples:
        >>> ras_signature("test_scene")
        "dGVzdF9zaWduYXR1cmU="
        >>> ras_signature("test_scene", sign_type=True)
        "dGVzdF9zaWduYXR1cmU_dHlwZT10cnVl"
    """
    try:
        # 使用默认公钥如果未提供
        if public_key_pem is None:
            public_key_pem = DEFAULT_RSA_PUBLIC_KEY

        # 格式化公钥
        formatted_key = format_public_key(public_key_pem)

        # 加载公钥
        public_key = RSA.import_key(formatted_key)
        cipher = PKCS1_v1_5.new(public_key)

        # 生成时间戳
        timestamp = int(time.time() * 1000)

        # 构建签名文本
        if sign_type:
            sign_text = f"{scene_id}&&{timestamp}&&true"
        else:
            sign_text = f"{scene_id}&&{timestamp}"

        # RSA加密生成签名
        encrypted_bytes = cipher.encrypt(sign_text.encode('utf-8'))
        signature = base64.b64encode(encrypted_bytes).decode('utf-8')

        log.info(f"场景ID {scene_id} 签名生成成功")
        return signature

    except Exception as e:
        log.error(f"生成场景ID签名失败: {str(e)}")
        raise


def calculate_file_md5(file_path: str) -> str:
    """
    计算文件的MD5哈希值

    Args:
        file_path: 文件路径

    Returns:
        文件的MD5哈希值

    Raises:
        FileNotFoundError: 文件不存在时抛出
        Exception: 其他计算错误时抛出
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"文件不存在: {file_path}")

    md5_hash = hashlib.md5()

    with open(file_path, 'rb') as f:
        for chunk in iter(lambda: f.read(8192), b""):
            md5_hash.update(chunk)

    return md5_hash.hexdigest()


def image_signature(file_path: str) -> Optional[str]:
    """
    生成图片文件的RSA签名

    该函数首先计算图片文件的MD5哈希值，然后使用RSA公钥对哈希值进行加密生成签名。

    Args:
        file_path: 图片文件路径

    Returns:
        生成的RSA签名字符串，如果失败则返回None

    Examples:
        >>> image_signature("test.png")
        "aW1hZ2Vfc2lnbmF0dXJl"
    """
    try:
        # 计算文件MD5
        md5_value = calculate_file_md5(file_path)
        log.info(f"文件 {file_path} 的MD5值: {md5_value}")

        # 格式化图片签名专用公钥
        formatted_key = format_public_key(IMAGE_SIGN_RSA_KEY)

        # 加载公钥
        public_key = RSA.import_key(formatted_key)
        cipher = PKCS1_v1_5.new(public_key)

        # RSA加密生成签名
        encrypted_bytes = cipher.encrypt(md5_value.encode("utf-8"))
        signature = base64.b64encode(encrypted_bytes).decode('utf-8')

        log.info(f"图片 {file_path} 签名生成成功")
        return signature

    except Exception as e:
        log.error(f"生成图片签名失败: {str(e)}")
        print(f"生成MD5哈希时出错: {e}")
        return None


if __name__ == "__main__":
    """主函数，用于测试图片签名功能"""
    # 测试图片签名
    test_image_path = "123123.png"
    log.info(f"正在测试图片签名功能，文件路径: {test_image_path}")

    signature = image_signature(test_image_path)
    if signature:
        log.info(f"图片签名结果: {signature}")
        print(f"图片签名: {signature}")
    else:
        log.error("图片签名生成失败")
        print("图片签名生成失败")