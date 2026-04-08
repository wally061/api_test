# -*- coding:utf-8 -*-
# @Date：2025/2/21 16:28
# @Author：wally


import re
from typing import Dict, Any, Callable, Union
from common.conf import conf
import jsonpath
from common.log import log


class EnvData:
    """
    存储用例要使用到的数据。
    """
    pass


def clear_EnvData_attrs() -> None:
    # 清理 EnvData里设置的属性
    for attr in dir(EnvData):
        if not attr.startswith("__"):
            delattr(EnvData, attr)


def _replace_value(value: Any, replace_func: Callable[[str], str]) -> Any:
    """
    通用的替换函数，处理单个值的替换逻辑
    value: 要替换的值
    replace_func: 替换函数，接受一个字符串参数，返回替换后的字符串
    """
    if value is not None and isinstance(value, str):
        return replace_func(value)
    elif isinstance(value, list):
        return [replace_func(item) if isinstance(item, str) else item for item in value]
    return value


def replace_case_by_regular(case: Dict[str, Any]) -> Dict[str, Any]:
    """
    对excel当中，读取出来的整条测试用例，做全部替换。
    包括url,request_data,expected,check_sql
    """
    for key, value in case.items():
        case[key] = _replace_value(value, replace_by_regular)
    log.info(f"正则表达式替换完成之后的请求数据：\n{case}")
    return case


def replace_by_regular(data: str) -> str:
    """
    将字符串当中，匹配#(.*?)#部分，替换换对应的真实数据。
    真实数据只从2个地方去获取：1个是配置文件当中的data区域 。另1个是，EvnData的类属性。
    data: 字符串
    return: 返回的是替换之后的字符串

    ps： 1个是配置文件当中的data区域 。另1个是，EvnData的类属性。必须都是字符串类型。
    """
    res = re.findall(r"#(.*?)#", data)  # 如果没有找到，返回的是空列表。
    # 标识符对应的值，来自：1、环境变量  2、配置文件
    if res:
        log.debug(f"找到需要替换的占位符：{res}")
        for item in res:
            # 得到标识符对应的值。
            value = None
            try:
                value = conf.get("data", item)
                log.debug(f"从配置文件获取到{item}的值：{value}")
            except Exception:
                pass

            if value is None:
                try:
                    value = getattr(EnvData, item)
                    log.debug(f"从环境变量获取到{item}的值：{value}")
                except AttributeError:
                    log.warning(f"未找到{item}的值，跳过替换")
                    continue

            # 再去替换原字符串
            data = data.replace(f"#{item}#", value)
            log.debug(f"替换占位符#{item}#为{value}")
    return data


def replace_mark_with_data(case: Dict[str, Any], mark: str, real_data: str) -> Dict[str, Any]:
    """
    遍历一个http请求用例涉及到的所有数据，如果说每一个数据有需要替换的，都会替换。
    case: excel当中读取出来一条数据。是个字典。
    mark: 数据当中的占位符。#值#
    real_data: 要替换mark的真实数据。
    """
    log.debug(f"开始替换占位符{mark}为{real_data}")

    def replace_func(value: str) -> str:
        return value.replace(mark, real_data) if mark in value else value

    for key, value in case.items():
        case[key] = _replace_value(value, replace_func)

    log.info(f"占位符替换完成：{mark} -> {real_data}")
    return case


def extract_data_from_response(extract_exprs: Union[str, Dict[str, str]], response_dict: Dict[str, Any]) -> None:
    """
    根据jsonpath提取表达式，从响应结果当中，提取数据并设置为环境变量EnvData类的类属性，作为全局变量使用。
    :param extract_exprs: 从excel当中读取出来的，提取表达式的字符串或字典。
    :param response_dict: http请求之后的响应结果。
    :return: None
    """
    log.info("开始从响应结果中提取数据")

    # 将提取表达式转换成字典
    try:
        extract_dict = eval(extract_exprs) if isinstance(extract_exprs, str) else extract_exprs
        log.info(f"要从响应结果当中提取的数据集为：\n{extract_dict}")

        # 遍历字典，key作为全局变量名，value是jsonpath提取表达式。
        for key, expr in extract_dict.items():
            try:
                # 提取数据
                log.debug(f"使用jsonpath表达式 '{expr}' 提取数据")
                json_result = jsonpath.jsonpath(response_dict, expr)
                log.info(f"提取数据：{json_result}")

                if json_result and len(json_result) > 0:
                    res = str(json_result[0])
                    # 设置环境变量
                    log.info(f"设置环境变量: key={key}, value={res}")
                    setattr(EnvData, key, res)
                else:
                    log.warning(f"无法从响应中提取路径 '{expr}'")
            except Exception as e:
                log.error(f"提取键'{key}'的数据时出错: {str(e)}")
    except Exception as e:
        log.error(f"处理提取表达式时出错: {str(e)}")

    log.info("响应数据提取完成")


if __name__ == "__main__":
    response =  {'code': '200', 'message': 'OK', 'timestamp': '1767605606400', 'data': {'id': '928333944636575744', 'termNo': 'AND202605', 'enrollStartTime': '1767605180000', 'enrollEndTime': '1767776400000', 'voteStartTime': '1767862800000', 'voteEndTime': '1767952800000', 'status': 'ENROLLING', 'chainRefId': '196', 'current': False, 'voteAddress': 'gea1f8xqt9ylg0s3y2m88jpd8qvrd9zwtju3cny3qn', 'starLevel': 0, 'invitationQuantity': 0, 'groupOrganizationRoles': ['GUEST', 'MEMBER'], 'ans': '0.01'}}
    extr = {'id': '$..id'}
    extract_data_from_response(extr, response)
    case = {'id': '#id#'}

    case = replace_case_by_regular(case)
    print(f'结果{case}')

    for key, value in case.items():
        print(key, value)

