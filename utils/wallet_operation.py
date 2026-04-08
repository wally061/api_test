# -*- coding:utf-8 -*-
# @Date：2025/9/30 10:17
# @Author：wally

import hashlib
import ecdsa
import binascii
import sys
import os
from typing import Tuple

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mnemonic import Mnemonic
from cosmospy import seed_to_privkey, pubkey_to_address
from cosmospy._wallet import privkey_to_pubkey

from common.log import log


class WalletTools:

    def generate_wallet(self, path: str = "m/44'/118'/0'/0/0", hrp: str = "gea") -> Tuple[str, str, str, str, bytes]:
        """
        生成 Cosmos 钱包

        Args:
            path: BIP32 导出路径，默认为 Cosmos 的标准路径
            hrp: 地址的人类可读部分，什么项目填什么，类似gea项目就填gea,me项目就填me

        Returns:
            Tuple[str, str, str, str, bytes]: (address, private_key, public_key, mnemonic, private_bytes)
                - address: 钱包地址
                - private_key: 私钥十六进制字符串
                - public_key: 公钥十六进制字符串
                - mnemonic: 助记词
                - private_bytes: 私钥字节

        Raises:
            ValueError: 如果参数不符合要求
            Exception: 如果钱包生成过程中出现任何错误
        """
        try:
            # 输入验证
            if not path:
                raise ValueError("BIP32路径不能为空")

            if not hrp:
                raise ValueError("人类可读前缀不能为空")

            # 生成助记词
            mnemo = Mnemonic("english")
            phrase = mnemo.generate(strength=128)  # 128 位强度生成 12 个单词的助记词

            # 从助记词生成私钥
            private = seed_to_privkey(phrase, path=path)

            # 从私钥生成公钥和地址
            pubkey = privkey_to_pubkey(private)

            address = pubkey_to_address(pubkey, hrp=hrp)
            private_key = binascii.hexlify(private).decode()
            pubkey_str = binascii.hexlify(pubkey).decode()

            log.info(f"address: {address}")
            log.info(f"private_key: {private_key}")
            log.info(f"public_key: {pubkey_str}")
            log.info(f"mnemonic: {phrase}")
            return address, private_key, pubkey_str, phrase, private
        except ValueError as e:
            log.error(f"参数错误: {str(e)}")
            raise
        except Exception as e:
            log.error(f"生成钱包失败: {str(e)}")
            raise

    def sign(self, message: str, private: bytes) -> str:
        """
        对消息进行签名

        Args:
            message: 要签名的消息
            private: 私钥字节

        Returns:
            str: 签名结果，十六进制字符串格式

        Raises:
            ValueError: 如果参数不符合要求
            Exception: 如果签名过程中出现任何错误
        """
        try:
            # 输入验证
            if not message:
                raise ValueError("要签名的消息不能为空")

            if not isinstance(private, bytes):
                raise ValueError("私钥必须是字节类型")

            if len(private) != 32:
                raise ValueError(f"无效的私钥长度: {len(private)}字节，SECP256k1私钥必须是32字节")

            message_bytes = message.encode("utf-8")

            privkey = ecdsa.SigningKey.from_string(private, curve=ecdsa.SECP256k1)
            signature_compact = privkey.sign_deterministic(
                message_bytes, hashfunc=hashlib.sha256, sigencode=ecdsa.util.sigencode_string_canonize
            )

            signature_base64_str = binascii.hexlify(signature_compact).decode().upper()
            return signature_base64_str
        except ValueError as e:
            log.error(f"参数错误: {str(e)}")
            raise
        except Exception as e:
            log.error(f"签名失败: {str(e)}")
            raise


if __name__ == '__main__':
    # 创建钱包工具实例
    wallet_tools = WalletTools()

    try:
        # 生成钱包
        address, private_key, pubkey, mnemonic, private_bytes = wallet_tools.generate_wallet()

        # 使用生成的私钥进行签名测试
        test_message = "Hello, Cosmos!"
        signature = wallet_tools.sign(test_message, private_bytes)

        log.info(f"测试签名结果: {signature}")
        log.info(f"签名测试成功！")

    except Exception as e:
        log.error(f"测试失败: {str(e)}")
