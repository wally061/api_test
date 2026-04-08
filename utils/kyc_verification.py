# -*- coding:utf-8 -*-
# @Date：2025/9/30 15:28
# @Author：wally
"""
账户注册与KYC自动化脚本

该脚本自动执行以下流程：
1. 生成Cosmos钱包
2. 在GEA应用中注册账户
3. 执行KYC验证步骤
4. 将用户数据写入Excel用于测试目的

脚本使用循环创建多个配置参数的测试账户。
"""

from typing import Dict, List
from utils.register import (
gea_app_register, user_submit_document, user_facedetect,
    send_code_v2, get_account, user_certification, kyc_audit
)
from utils.wallet_operation import WalletTools
from common.execl import ExcelDataProcessor as ExcelProcessor
from common.conf import conf
from common.log import log

# 配置参数
env_config = {
    "environment": conf.get("services", "service"),
    "account_count": 1,  # 要创建的测试账户数量
    "nation_code": "CHN",  # 注册国家代码
    "invitation_code": None  # 可选的邀请码
}


def create_test_accounts() -> List[Dict[str, str]]:
    """
    创建多个测试账户，包含钱包生成和KYC验证。

    该函数执行以下操作：
    1. 生成指定数量的Cosmos钱包
    2. 为每个钱包注册应用账户
    3. 执行KYC文档提交和人脸识别
    4. 发起并审核KYC认证
    5. 将账户数据写入Excel

    Returns:
        List[Dict[str, str]]: 成功创建的账户列表，包含手机号信息
    """
    success_count = 0
    failed_count = 0
    accounts = []

    # 预先创建Excel处理器实例，提高性能
    excel_processor = ExcelProcessor()

    print("开始执行账户注册与KYC自动化...")
    log.info(f"环境: {env_config['environment']}")
    log.info(f"要创建的账户数量: {env_config['account_count']}")

    for i in range(env_config['account_count']):
        try:
            print(f"\n正在创建账户 {i + 1}/{env_config['account_count']}...")

            # 生成新钱包
            wallet = WalletTools()
            address, private_key, public_key, phrase, private_bytes = wallet.generate_wallet()
            log.info(f"生成钱包成功，地址: {address}")

            # 获取账户凭证
            account = get_account()
            log.info(f"获取账户凭证成功: {account}")

            # 发送验证码
            send_code_v2(account)
            log.info("发送验证码成功")

            # 注册账户
            register_response = gea_app_register(account, invitation_code=env_config['invitation_code'])
            token = register_response['data']['token']
            uid = register_response['data']['uid']
            log.info(f"注册账户成功，UID: {uid}")

            # 签署消息进行验证
            wallet.sign("TEXT", private_bytes)
            log.info("签署消息验证成功")

            # 提交KYC文档
            user_submit_document(address, token, nation=env_config['nation_code'])
            log.info("提交KYC文档成功")

            # 执行人脸识别
            user_facedetect(address, uid, token)
            log.info("执行人脸识别成功")

            # 从认证中获取用户ID
            user_id = user_certification(token)['data']['userId']
            log.info(f"获取用户ID成功: {user_id}")

            # 审核KYC认证
            kyc_uid = kyc_audit(user_id)
            log.info(f"审核KYC认证成功，UID: {kyc_uid}")

            # 准备写入Excel的数据
            test_data = [{
                "user_id": str(user_id),
                "Uid": kyc_uid,
                "address": address,
                "account": account,
                "private_key": private_key,
                "nation_code": env_config['nation_code'],
                "status": "WAIT_AUDIT",
                "token": token,
                "is_join_community": "NO"
            }]

            # 写入数据到Excel
            excel_processor.write_data(env_config['environment'], test_data, key_column="Uid")
            log.info(f"写入Excel成功")

            print(f"账户 {i + 1} 创建成功！用户账号: {account}, 地址: {address}",f"私钥：{private_key}")
            accounts.append({"phone": account})
            success_count += 1

        except Exception as e:
            log.error(f"创建账户 {i + 1} 失败: {str(e)}")
            failed_count += 1
            continue

    # 输出统计结果
    log.info(f"\n账户创建流程已完成！")
    log.info(f"总账户数: {env_config['account_count']}")
    log.info(f"成功创建: {success_count}")
    log.info(f"创建失败: {failed_count}")

    return accounts


if __name__ == "__main__":
    """
    脚本的主入口点
    """
    try:
        create_test_accounts()
    except Exception as e:
        log.error(f"脚本执行失败: {str(e)}")
        raise
