# -*- coding:utf-8 -*-
# @Date：2024/12/31 15:25
# @Author：wally

import ast
import re

import requests

from common.conf import conf
from common.log import log


def send_request(request_mode: str, request_url: str, request_data=None, request_headers=None, token=None,
                 platform=None, files=None):
    """
    发送HTTP请求

    Args:
        request_mode: 请求方法（GET/POST/PUT/DELETE）
        request_url: 请求URL路径
        request_data: 请求数据
        request_headers: 请求头
        token: 认证令牌
        platform: 平台类型（app/admin）
        files: 文件数据

    Returns:
        response: HTTP响应对象
    """
    url = __url(request_url)
    log.info(f"请求的URL:{url}")
    header = __headers(request_headers, token, platform)
    log.info(f"请求头:{header}")
    mode = request_mode.upper()
    data = __request_data(request_data)
    log.info(f"请求数据:{data}")

    try:
        # 使用字典映射替代多个if-elif分支
        request_funcs = {
            "POST": requests.post,
            "GET": requests.get,
            "PUT": requests.put,
            "DELETE": requests.delete
        }

        if mode not in request_funcs:
            log.error(f"不支持的请求方法: {mode}")
            raise ValueError(f"不支持的请求方法: {mode}")

        func = request_funcs[mode]
        if mode == "GET":
            response = func(url, params=data, headers=header)
        else:
            response = func(url, json=data, headers=header, files=files)

        # response.raise_for_status()  # 抛出HTTP错误
        log.info(f"响应状态码: {response.status_code}")
        try:
            log.info(f"响应数据: {response.json()}")
        except ValueError:
            log.info(f"响应数据: {response.text} (非JSON格式)")
        return response
    except requests.exceptions.RequestException as e:
        log.error(f"请求失败: {e}")
        raise


def __headers(request_headers=None, token=None, platform=None):
    """
    构建请求头
    """
    service = conf.get("services", "service")
    if request_headers:
        headers_data = request_headers
        if isinstance(headers_data, str):
            try:
                headers_data = ast.literal_eval(headers_data)
            except (ValueError, SyntaxError):
                log.error("请求头格式错误，无法解析")
                headers_data = {}
    else:
        header_key = "app_headers" if platform == "app" else "admin_headers"
        header_data = conf.get(f"{service}", header_key)
        try:
            headers_data = ast.literal_eval(header_data)
        except (ValueError, SyntaxError):
            log.error(f"{header_key}配置格式错误")
            headers_data = {}

    if token:
        headers_data['Authorization'] = token
    return headers_data


def __url(url):
    """
    构建完整的请求URL
    """
    service = conf.get("services", "service")
    # 根据URL前缀选择合适的主机
    host_key = "admin_host" if url.startswith(('/admin', '/api')) else "host"
    host = conf.get(f"{service}", host_key)
    pattern = r'^(http|https):\/\/'
    request_url = url if re.match(pattern, url) else host + url
    return request_url


def __request_data(data):
    """
    处理请求数据
    """
    if data is not None and isinstance(data, str):
        # 替换JSON null为Python None，便于ast.literal_eval解析
        data = data.replace('null', 'None')
        try:
            data = ast.literal_eval(data)
        except (ValueError, SyntaxError):
            log.error("请求数据格式错误，无法解析")
            data = {}
    return data


if __name__ == '__main__':
    # from utils.capt import sms_captcha, login_code
    #
    # login_url = "/admin/login"
    # mode = "POST"
    # uuid = sms_captcha()
    # code = login_code()
    # data = {"username": "wally", "password": "Aa123456", "code": f"{code}", "uuid": f"{uuid}"}
    # response = send_request(mode, login_url, data)
    pass
