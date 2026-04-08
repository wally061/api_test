# -*- coding:utf-8 -*-
# @Date：2025/1/2 10:05
# @Author：wally

import pytest
import allure
from typing import  Dict, Any, Tuple

from common.handle_request import send_request
from common.read_yaml import request_datas
from common.handle_datas import extract_data_from_response, replace_case_by_regular
from common.log import log
from common.conf import conf

# 获取当前环境
environment = conf.get("services", "service")
log.info(f"当前测试环境: {environment}")


@pytest.mark.usefixtures("logins_token")
class TestAdministratorQuery:
    """
    管理员查询相关测试用例
    """

    @pytest.mark.parametrize("datas", request_datas)
    def test_administrator_query(self, logins_token: Tuple[str, str], datas: Dict[str, Any]) -> None:
        """
        管理员查询测试用例

        Args:
            logins_token: 登录令牌元组，第一个元素为admin令牌，第二个元素为app令牌
            datas: 测试数据，包含请求方法、URL、请求数据等信息
        """
        # 设置allure动态属性
        allure.dynamic.story(datas["module"])
        allure.dynamic.title(datas["test_name"])

        # 提取测试名称
        test_name = datas["test_name"]
        log.info(f"------------- 用例名称：{test_name} ---------------")

        # 提取请求数据
        request_data = datas["request_data"]
        log.info(f"提取的请求数据为：{request_data}")

        # 根据平台选择对应的令牌
        platform = datas["platform"].lower()
        token = logins_token[1] if platform == "app" else logins_token[0]
        log.info(f"使用平台: {platform}, 令牌: {token[:10]}...")

        # 替换请求数据中的占位符
        if datas.get("replace"):
            log.debug(f"替换前的请求数据: {request_data}")
            request_data = replace_case_by_regular(request_data)
            log.info(f"替换后的请求数据: {request_data}")

        # 发送请求
        log.info(f"发送{platform}请求: {datas['method']} {datas['url']}")
        response = send_request(
            datas["method"],
            datas["url"],
            request_data,
            token=token
        )

        # 提取响应状态码和响应数据
        status_code = response.status_code
        response_json = response.json()
        log.info(f"响应状态码: {status_code}")
        log.info(f"响应数据: {response_json}")

        # 提取响应数据（如果需要）
        if datas.get("extract_data"):
            log.info(f"开始提取响应数据: {datas['extract_data']}")
            extract_data_from_response(datas["extract_data"], response_json)

        # 断言检查（如果有预期结果）
        if datas.get("expect"):
            log.info(f"开始断言检查: {datas['expect']}")
            expected_message = datas["expect"]["message"]
            actual_message = response_json.get("message")

            # 使用更详细的断言信息
            assert actual_message == expected_message, \
                f"断言失败: 预期message为'{expected_message}'，实际为'{actual_message}'"

            log.info(f"断言成功: message匹配预期值")

        log.info(f"------------- 用例 '{test_name}' 执行完成 ---------------")


if __name__ == "__main__":
    # 直接运行时的入口
    pytest.main([__file__, "-v"])
