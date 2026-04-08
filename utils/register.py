# -*- coding:utf-8 -*-
# @Date：2025/9/30 10:24
# @Author：wally
"""
GEA应用测试工具

功能：
- 用户注册
- 验证码发送
- KYC认证相关操作
- 钱包地址导入
- 图片上传
- 管理员KYC审核

使用说明：
1. 确保已配置正确的环境变量
2. 调用相应的函数执行测试操作
"""

from typing import Dict, Any, Optional, Tuple
from jsonpath import jsonpath
import requests

from common.handle_request import send_request
from common.conf import conf
from common.log import log
from utils.rsa import ras_signature, image_signature
from utils.generate_test_data import generate_email, generate_idcard, generate_phone

# 获取配置
environment = conf.get("services", "service")
app_headers = conf.get(f"{environment}", "app_headers")
log.info(f"当前测试环境: {environment}")

# 常量定义
DEFAULT_CODE = "123456"  # 测试环境默认验证码
DEFAULT_PASSWORD = "8a6f2805b4515ac12058e79e66539be9"  # 默认密码
DEFAULT_PHONE_CODE = "86"  # 默认手机号国家码


def gea_app_register(
        account: str,
        invitation_code: Optional[str] = None,
        code: str = DEFAULT_CODE,
        agreement: bool = True,
        phone_code: str = DEFAULT_PHONE_CODE
) -> Dict[str, Any]:
    """
    GEA应用用户注册

    Args:
        account (str): 注册账号，可以是手机号或邮箱
        invitation_code (str, optional): 邀请码，默认使用官网邀请码
        code (str, optional): 验证码，默认使用测试环境验证码123456
        agreement (bool, optional): 是否同意用户协议，默认True
        phone_code (str, optional): 手机号国家码，默认86

    Returns:
        Dict[str, Any]: 注册响应数据

    Raises:
        Exception: 注册失败时
    """
    try:
        log.info(f"执行用户注册，账号: {account}")

        # 准备注册数据
        url = "/user/register"
        signature = ras_signature(url)

        # 处理邀请码
        if invitation_code is None:
            is_official_invite_code = True
            invitation_code = ""
        else:
            is_official_invite_code = False

        data = {
            "agreement": agreement,  # 是否签署用户协议
            "code": code,  # 验证码
            "confirmPassword": DEFAULT_PASSWORD,  # 确认密码
            "inviteCode": invitation_code,  # 邀请码
            "password": DEFAULT_PASSWORD,  # 密码
            "phone": account,  # 手机号
            "email": account,  # 邮箱
            "phoneCode": phone_code,  # 手机号国家码
            "isOfficialInviteCode": is_official_invite_code  # 是否使用官网邀请码
        }

        # 根据账号类型调整数据
        if "@" in account:
            # 邮箱注册，移除手机号相关字段
            data.pop("phone")
            data.pop("phoneCode")
            log.debug("使用邮箱注册模式")
        else:
            # 手机号注册，移除邮箱字段
            data.pop("email")
            log.debug("使用手机号注册模式")

        # 设置请求头
        device = account
        headers = {
            "signature": signature,  # 加密签名
            "deviceSystemVersion": "13",  # 设备系统版本号
            "deviceName": "INFINIX InfinixX6525",  # 设备名称
            "device": device,  # 设备ID
            "timeZone": "Asia / Shanghai",
            "appVersion": "1.0.0",
            "appDisplayName": "GEA",
            "way": "ANDROID",  # 注册渠道
            "language": "zh_TW"
        }

        # 发送注册请求
        log.debug(f"发送注册请求，URL: {url}, 数据: {data}")
        response = send_request("post", url, data, headers)
        response_data = response.json()

        # 提取并保存token
        token = response_data['data']['token']
        conf.set(f"{environment}", "app_headers", str(headers))
        conf.set(f"{environment}", "app_token", token)
        log.info(f"注册成功，保存token: {token[:10]}...")

        return response_data

    except Exception as e:
        log.error(f"用户注册失败: {e}")
        raise


def upload_pictures(token: str) -> str:
    """
    上传图片到服务器

    Args:
        token (str): 认证token

    Returns:
        str: 上传后的图片URL

    Raises:
        Exception: 图片上传失败时
    """
    try:
        log.info("上传图片")

        # 准备图片签名
        signlist = image_signature("123123.png")
        service = conf.get("services", "service")
        host = conf.get(f"{service}", "host")
        url = f"{host}/file/public/encrypt/batch/uploadImage"

        payload = {
            'signList': signlist
        }

        # 准备文件数据
        files = {"fileList": ('123123.png', open('123123.png', 'rb'), 'image/png')}

        # 设置请求头
        headers = {
            'way': 'ANDROID',
            'language': 'zh_TW',
            'deviceSystemVersion': '30',
            'deviceName': 'vivo V2158A',
            'device': '123123',
            'appVersion': '3.0 .2',
            'Authorization': token
        }

        # 发送上传请求
        log.debug(f"发送图片上传请求，URL: {url}")
        response = requests.request("POST", url, headers=headers, data=payload, files=files)
        response_data = response.json()

        # 提取图片URL
        img_url = jsonpath(response_data, "$..url")[0]
        log.info(f"图片上传成功，URL: {img_url}")

        return img_url

    except Exception as e:
        log.error(f"图片上传失败: {e}")
        raise


def user_submit_document(
        address: str,
        token: str,
        nation: str = "CHN"
) -> Dict[str, Any]:
    """
    提交用户KYC认证信息

    Args:
        address (str): 钱包地址
        token (str): 认证token
        nation (str, optional): 国家简称，默认CHN

    Returns:
        Dict[str, Any]: 提交响应数据

    Raises:
        Exception: 提交失败时
    """
    try:
        log.info(f"提交用户KYC认证信息，钱包地址: {address}")

        # 生成身份证号
        idcard = generate_idcard()

        # 准备认证数据
        url = "/user/kyc/biz/v1/submitDocument"
        data = {
            "address": address,
            "firstName": f"test{idcard}",
            "gender": "MAN",
            "idCard": "https://public.meuat.xyz/2025/05/29/cdbede24e254474e5ad7899a04752d8a.jpg",
            "idCardReverse": "https://public.meuat.xyz/2025/06/20/f10a547154936e8ad243dd6b048481f2.jpg",
            "idNumber": idcard,
            "inviter": "",
            "isForeverTime": False,
            "lastName": "test",
            "licenseType": "ID_CARD",
            "middleName": "",
            "nation": nation,
            "publicKey": "MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAz6n40Rc5lKtRIfLoyUatvmM42gwJtXLCgPqdqDJ0r0CulyjqOEFyLrdOwuTF/EEHm9F8H2ZDXwuDXGKV+omSHoaTLyAA7klF+6O2A+F7SrGOKIJTolk6Ws7oiTh24ROzmpk43Iy1F5f3hfsb2raa6jyGT79Y5O+1+WvhpYLPDjYOBUbEbYzPguzggcQSX2HUBcX10uYJckXMME4UyY+tSV9TcgkDwcGO/7lZhn0huweCEsbYxD91qhNMMWf7x+l8PG4gjvcN9LhodpohIFqcBu5GLIycK3lO+id5hK9XdGlmzPOwbnG0OAr3QXxgU3LZ/BfTXfxJof5aNyYEhtMmowIDAQAB",
            "reSubmit": False,
            "nationContinueToCertification": True  # IP国家不一致是否继续认证
        }

        # 发送提交请求
        log.debug(f"发送KYC认证信息提交请求，URL: {url}")
        response = send_request("post", url, data, app_headers, token=token)
        response_data = response.json()

        log.info(f"KYC认证信息提交成功")
        return response_data

    except Exception as e:
        log.error(f"KYC认证信息提交失败: {e}")
        raise


def user_certification(token: str) -> Dict[str, Any]:
    """
    查询用户KYC认证信息

    Args:
        token (str): 认证token

    Returns:
        Dict[str, Any]: 用户KYC信息

    Raises:
        Exception: 查询失败时
    """
    try:
        log.info("查询用户KYC认证信息")

        url = "/user/home/userDetailInfo"
        response = send_request("GET", url, app_headers, token=token)
        response_data = response.json()

        log.debug(f"用户KYC信息查询成功: {response_data}")
        return response_data

    except Exception as e:
        log.error(f"查询用户KYC信息失败: {e}")
        raise


def user_facedetect(
        address: str,
        uid: str,
        token: str
) -> requests.Response:
    """
    提交用户人脸信息

    Args:
        address (str): 钱包地址
        uid (str): 用户ID
        token (str): 认证token

    Returns:
        requests.Response: 提交响应对象

    Raises:
        Exception: 提交失败时
    """
    try:
        log.info(f"提交用户人脸信息，钱包地址: {address}, 用户ID: {uid}")

        # 上传图片获取URL
        image = upload_pictures(token)
        signlist = image_signature("123123.png")

        # 生成签名
        public_key_pem = "MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAz6n40Rc5lKtRIfLoyUatvmM42gwJtXLCgPqdqDJ0r0CulyjqOEFyLrdOwuTF/EEHm9F8H2ZDXwuDXGKV+omSHoaTLyAA7klF+6O2A+F7SrGOKIJTolk6Ws7oiTh24ROzmpk43Iy1F5f3hfsb2raa6jyGT79Y5O+1+WvhpYLPDjYOBUbEbYzPguzggcQSX2HUBcX10uYJckXMME4UyY+tSV9TcgkDwcGO/7lZhn0huweCEsbYxD91qhNMMWf7x+l8PG4gjvcN9LhodpohIFqcBu5GLIycK3lO+id5hK9XdGlmzPOwbnG0OAr3QXxgU3LZ/BfTXfxJof5aNyYEhtMmowIDAQAB"
        signature = ras_signature(uid, public_key_pem, 1)

        # 准备人脸数据
        path = "/user/kyc/biz/v1/faceDetect"
        data = {
            "address": address,
            "detectResult": True,
            "faceImage": image,
            "faceImageFive": image,
            "faceImageFour": image,
            "faceImageThree": image,
            "faceImageTwo": image,
            "signature": signature,
            "faceInfo": signlist
        }

        # 发送人脸提交请求
        log.debug(f"发送人脸信息提交请求，URL: {path}")
        response = send_request("post", path, data, app_headers, token=token)

        log.info(f"人脸信息提交成功")
        return response

    except Exception as e:
        log.error(f"人脸信息提交失败: {e}")
        raise


def send_code_v2(account: str) -> Dict[str, Any]:
    """
    发送注册验证码

    Args:
        account (str): 注册账号，可以是手机号或邮箱

    Returns:
        Dict[str, Any]: 发送响应数据

    Raises:
        Exception: 发送失败时
    """
    try:
        log.info(f"发送注册验证码，账号: {account}")

        # 准备发送验证码数据
        url = "/user/verification/send/code/v2"
        signature = ras_signature(url)

        data = {
            "phone": account,
            "phoneCode": DEFAULT_PHONE_CODE,
            "email": account,
            "userToken": "userToken_ab76147895f2",
            "securityItem": "PHONE",
            "useType": "REGISTER",
            "userId": 0,
            "signature": signature,
            "captchaVerifyParam": "captchaVerifyParam_9e9c4c384036",
            "sceneId": url
        }

        # 根据账号类型调整数据
        if "@" in account:
            # 邮箱验证码
            data.pop("phone")
            data["securityItem"] = "EMAIL"
            log.debug("发送邮箱验证码")
        else:
            # 手机号验证码
            data.pop("email")
            data["securityItem"] = "PHONE"
            log.debug("发送手机号验证码")

        # 设置请求头
        headers = {
            'Accept': '*/*',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Content-Type': 'application/json',
            'User-Agent': 'PostmanRuntime-ApipostRuntime/1.1.0',
            'way': 'WEB'
        }

        # 发送验证码请求
        log.debug(f"发送验证码请求，URL: {url}")
        response = send_request("post", url, data, headers)
        response_data = response.json()

        log.info(f"验证码发送成功")
        return response_data

    except Exception as e:
        log.error(f"验证码发送失败: {e}")
        raise


def get_account(account_type: str = "phone") -> str:
    """
    获取随机测试账号

    Args:
        account_type (str): 账号类型，可选值: phone, email，默认为phone

    Returns:
        str: 随机生成的测试账号

    Raises:
        ValueError: 不支持的账号类型
    """
    log.info(f"生成随机测试账号，类型: {account_type}")

    if account_type == "phone":
        account = generate_phone()
    elif account_type == "email":
        account = generate_email()
    else:
        error_msg = f"不支持的账号类型: {account_type}，目前只支持phone、email两种类型"
        log.error(error_msg)
        raise ValueError(error_msg)  # 使用正确的异常类型

    log.info(f"生成测试账号: {account}")
    return account


def user_address(
        public_key: str,
        sign: str,
        token: str
) -> Dict[str, Any]:
    """
    钱包导入地址并保存

    Args:
        public_key (str): 钱包公钥
        sign (str): 钱包私钥签名
        token (str): 认证token

    Returns:
        Dict[str, Any]: 保存响应数据

    Raises:
        Exception: 保存失败时
    """
    try:
        log.info("保存钱包地址")

        url = "/user/userAddress"
        data = {
            "pub": public_key,
            "sign": sign
        }

        # 发送保存请求
        log.debug(f"发送钱包地址保存请求，URL: {url}")
        response = send_request("post", url, data, app_headers, token=token)
        response_data = response.json()

        log.info("钱包地址保存成功")
        return response_data

    except Exception as e:
        log.error(f"钱包地址保存失败: {e}")
        raise


def kyc_user(user_id: str) -> Tuple[str, str, Any, str]:
    """
    获取用户KYC信息

    Args:
        user_id (str): 用户ID

    Returns:
        Tuple[str, str, Any, str]: (kyc_id, uid, admin_headers, admin_token)

    Raises:
        Exception: 查询失败时
    """
    try:
        log.info(f"查询用户KYC信息，用户ID: {user_id}")

        url = f"/admin/kyc/user/{user_id}"
        admin_token = conf.get(f"{environment}", "token")
        admin_headers = conf.get(f"{environment}", "admin_headers")

        # 发送查询请求
        log.debug(f"发送用户KYC信息查询请求，URL: {url}")
        response = send_request("GET", url, None, admin_headers, token=admin_token)
        response_data = response.json()

        # 提取KYC ID和UID
        kyc_id = jsonpath(response_data, "$..id")[0]
        uid = jsonpath(response_data, "$..uid")[0]

        log.info(f"用户KYC信息查询成功，KYC ID: {kyc_id}, UID: {uid}")
        return kyc_id, uid, admin_headers, admin_token

    except Exception as e:
        log.error(f"查询用户KYC信息失败: {e}")
        raise


def kyc_audit(
        user_id: str,
        review_type: str = "AUDIT_SUCCESS"
) -> str:
    """
    管理员审核用户KYC

    Args:
        user_id (str): 用户ID
        review_type (str, optional): 审核类型，默认AUDIT_SUCCESS（审核通过）

    Returns:
        str: 用户UID

    Raises:
        Exception: 审核失败时
    """
    try:
        log.info(f"审核用户KYC，用户ID: {user_id}, 审核类型: {review_type}")

        # 获取用户KYC信息
        kyc_id, uid, admin_headers, admin_token = kyc_user(user_id)

        # 准备审核数据
        kyc_audit_url = "/admin/kyc/audit"
        kyc_audit_data = {
            "auto": True,
            "kycId": kyc_id,
            "memo": "",
            "nation": "",
            "reviewType": review_type
        }

        # 发送审核请求
        log.debug(f"发送KYC审核请求，URL: {kyc_audit_url}")
        send_request("post", kyc_audit_url, kyc_audit_data, admin_headers, token=admin_token)

        log.info(f"用户KYC审核成功，用户ID: {user_id}")
        return uid

    except Exception as e:
        log.error(f"用户KYC审核失败: {e}")
        raise


if __name__ == "__main__":
    """
    主程序入口，用于测试功能
    """
    try:
        # 测试管理员KYC审核
        token = conf.get(f"{environment}", "app_token")
        user_info = user_certification(token)
        user_id = user_info["data"]['userId']
        kyc_audit(user_id)
        log.info("测试完成")
    except Exception as e:
        log.error(f"测试失败: {e}")
        exit(1)
