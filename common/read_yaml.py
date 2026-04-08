# -*- coding:utf-8 -*-
# @Date：2025/2/19 13:40
# @Author：wally

import os
import yaml

from common.handle_path import yaml_path


def read_yaml(path=None):
    """
    读取YAML文件或目录中的所有YAML文件，并返回处理后的数据列表

    功能：
    - 支持读取单个YAML文件
    - 支持递归读取目录中的所有YAML文件
    - 过滤掉skip字段为True的数据
    - 按id字段对数据进行排序

    Args:
        path (str): YAML文件路径或目录路径，默认为None（使用默认yaml_path）

    Returns:
        list: 处理后的YAML数据列表，按id字段排序

    Raises:
        TypeError: 当path参数类型不正确时
        FileNotFoundError: 当指定的文件或目录不存在时
    """
    # 初始化结果列表
    datas = []

    # 如果path为None，使用默认的yaml_path
    if path is None:
        path = yaml_path

    # 验证path参数类型
    if not isinstance(path, str):
        raise TypeError(f"path参数必须是字符串类型，当前类型: {type(path)}")

    try:
        # 检查path是文件还是目录
        if os.path.isfile(path):
            # 如果是文件，检查是否为YAML文件
            if path.lower().endswith(('.yaml', '.yml')):
                # 读取单个YAML文件
                datas.extend(_process_yaml_file(path))
        elif os.path.isdir(path):
            # 如果是目录，查找所有YAML文件并处理
            yaml_files = find_yaml_files(path)
            for yaml_file in yaml_files:
                datas.extend(_process_yaml_file(yaml_file))
        else:
            # 路径不存在
            raise FileNotFoundError(f"指定的路径不存在: {path}")

        # 在所有数据收集完成后，按id字段排序
        datas.sort(key=lambda x: x["id"])

        return datas
    except Exception as e:
        raise RuntimeError(f"读取YAML文件失败: {e}")


def _process_yaml_file(file_path):
    """
    处理单个YAML文件，返回过滤后的数据列表

    Args:
        file_path (str): YAML文件路径

    Returns:
        list: 处理后的YAML数据列表
    """
    processed_data = []

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)

            if isinstance(data, list):
                # 处理列表类型数据
                for item in data:
                    # 检查是否需要跳过，默认不跳过（如果skip字段不存在）
                    if not item.get("skip", False):
                        processed_data.append(item)
            elif isinstance(data, dict):
                # 处理字典类型数据
                if not data.get("skip", False):
                    processed_data.append(data)
            # 忽略其他类型的数据（如None、字符串等）

    except yaml.YAMLError as e:
        raise RuntimeError(f"解析YAML文件失败: {file_path}, 错误: {e}")
    except IOError as e:
        raise RuntimeError(f"读取文件失败: {file_path}, 错误: {e}")

    return processed_data


def find_yaml_files(path=None):
    """
    递归查找目录中所有 .yaml 或 .yml 文件

    Args:
        path (str): 要搜索的目录路径，默认为None（使用默认yaml_path）

    Returns:
        list: 找到的YAML文件路径列表

    Raises:
        TypeError: 当path参数类型不正确时
        FileNotFoundError: 当指定的目录不存在时
    """
    # 如果path为None，使用默认的yaml_path
    if path is None:
        path = yaml_path

    # 验证path参数类型
    if not isinstance(path, str):
        raise TypeError(f"path参数必须是字符串类型，当前类型: {type(path)}")

    # 验证目录是否存在
    if not os.path.isdir(path):
        raise FileNotFoundError(f"指定的目录不存在: {path}")

    yaml_files = []

    try:
        with os.scandir(path) as entries:
            for entry in entries:
                if entry.is_dir():
                    # 递归搜索子目录
                    yaml_files.extend(find_yaml_files(entry.path))
                elif entry.is_file() and entry.name.lower().endswith(('.yaml', '.yml')):
                    # 添加匹配的 YAML 文件路径
                    yaml_files.append(entry.path)

        return yaml_files
    except Exception as e:
        raise RuntimeError(f"查找YAML文件失败: {e}")


# 示例用法
governance_committee_path = os.path.join(yaml_path, r"governance_committee")
print(f"Governance Committee YAML Path: {governance_committee_path}")
request_datas = read_yaml(governance_committee_path)

if __name__ == "__main__":
    # 测试读取单个YAML文件
    print("\n=== 测试读取单个YAML文件 ===")
    try:
        result = read_yaml(governance_committee_path)
        print(f"读取成功，共 {len(result)} 条数据")
        for item in result:
            print(f"ID: {item['id']}, Skip: {item.get('skip', False)}")
    except Exception as e:
        print(f"测试失败: {e}")

    # 测试读取目录
    print("\n=== 测试读取目录 ===")
    try:
        # 使用默认yaml_path目录
        result = read_yaml()
        print(f"读取成功，共 {len(result)} 条数据")
    except Exception as e:
        print(f"测试失败: {e}")
