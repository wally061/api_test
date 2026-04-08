# -*- coding:utf-8 -*-
# @Date：2024/12/31 15:03
# @Author：wally

import os
import configparser
from typing import Optional, Dict, List, Union, Any

from common.handle_path import conf_path
from common.log import log


class IniConfig:
    """
    INI配置文件处理类，提供完整的INI文件操作接口

    功能：
    - 读取INI文件
    - 写入INI文件
    - 获取配置值
    - 设置配置值
    - 删除配置项
    - 删除配置节
    - 检查配置项是否存在
    - 检查配置节是否存在

    示例用法：
        config = IniConfig("conf.ini")
        value = config.get("section", "option", default="default_value")
        config.set("section", "option", "new_value")
        config.save()
    """

    def __init__(self, file_path: Optional[str] = None):
        """
        初始化IniConfig对象

        Args:
            file_path (str, optional): INI文件路径，默认使用conf_path下的conf.ini
        """
        # 如果没有提供文件路径，使用默认路径
        if file_path is None:
            file_path = os.path.join(conf_path, "conf.ini")

        self.file_path = file_path
        self.config = configparser.ConfigParser()
        self._load()

    def _load(self) -> None:
        """
        加载INI文件内容
        """
        try:
            if os.path.exists(self.file_path):
                self.config.read(self.file_path, encoding='utf-8')
                log.info(f"成功加载INI文件: {self.file_path}")
            else:
                log.warning(f"INI文件不存在，将创建新文件: {self.file_path}")
        except Exception as e:
            log.error(f"读取INI文件时出错: {e}")

    def save(self) -> bool:
        """
        将当前配置写入到INI文件

        Returns:
            bool: 保存成功返回True，失败返回False
        """
        try:
            # 确保目录存在
            dir_path = os.path.dirname(self.file_path)
            if dir_path and not os.path.exists(dir_path):
                os.makedirs(dir_path, exist_ok=True)
                log.info(f"创建配置文件目录: {dir_path}")

            with open(self.file_path, 'w', encoding='utf-8') as configfile:
                self.config.write(configfile)
            log.info(f"成功保存INI文件: {self.file_path}")
            return True
        except Exception as e:
            log.error(f"写入INI文件时出错: {e}")
            return False

    def get(self, section: str, option: str, default: Optional[Any] = None) -> Any:
        """
        获取配置值

        Args:
            section (str): 配置节名称
            option (str): 配置项名称
            default (Any, optional): 默认值，当配置项不存在时返回

        Returns:
            Any: 配置值或默认值
        """
        try:
            if self.config.has_section(section) and self.config.has_option(section, option):
                return self.config.get(section, option)
            else:
                log.warning(f"配置项[{section}].[{option}]不存在，返回默认值: {default}")
                return default
        except Exception as e:
            log.error(f"获取配置值时出错: [{section}].[{option}], 错误: {e}")
            return default

    def getint(self, section: str, option: str, default: int = 0) -> int:
        """
        获取整数类型的配置值

        Args:
            section (str): 配置节名称
            option (str): 配置项名称
            default (int, optional): 默认值，当配置项不存在或无法转换时返回

        Returns:
            int: 整数类型的配置值或默认值
        """
        try:
            if self.config.has_section(section) and self.config.has_option(section, option):
                return self.config.getint(section, option)
            else:
                log.warning(f"配置项[{section}].[{option}]不存在，返回默认值: {default}")
                return default
        except ValueError as e:
            log.error(f"配置值转换为整数失败: [{section}].[{option}], 错误: {e}")
            return default
        except Exception as e:
            log.error(f"获取配置值时出错: [{section}].[{option}], 错误: {e}")
            return default

    def getfloat(self, section: str, option: str, default: float = 0.0) -> float:
        """
        获取浮点数类型的配置值

        Args:
            section (str): 配置节名称
            option (str): 配置项名称
            default (float, optional): 默认值，当配置项不存在或无法转换时返回

        Returns:
            float: 浮点数类型的配置值或默认值
        """
        try:
            if self.config.has_section(section) and self.config.has_option(section, option):
                return self.config.getfloat(section, option)
            else:
                log.warning(f"配置项[{section}].[{option}]不存在，返回默认值: {default}")
                return default
        except ValueError as e:
            log.error(f"配置值转换为浮点数失败: [{section}].[{option}], 错误: {e}")
            return default
        except Exception as e:
            log.error(f"获取配置值时出错: [{section}].[{option}], 错误: {e}")
            return default

    def getboolean(self, section: str, option: str, default: bool = False) -> bool:
        """
        获取布尔类型的配置值

        Args:
            section (str): 配置节名称
            option (str): 配置项名称
            default (bool, optional): 默认值，当配置项不存在或无法转换时返回

        Returns:
            bool: 布尔类型的配置值或默认值
        """
        try:
            if self.config.has_section(section) and self.config.has_option(section, option):
                return self.config.getboolean(section, option)
            else:
                log.warning(f"配置项[{section}].[{option}]不存在，返回默认值: {default}")
                return default
        except ValueError as e:
            log.error(f"配置值转换为布尔值失败: [{section}].[{option}], 错误: {e}")
            return default
        except Exception as e:
            log.error(f"获取配置值时出错: [{section}].[{option}], 错误: {e}")
            return default

    def set(self, section: str, option: str, value: Union[str, int, float, bool]) -> bool:
        """
        设置配置值

        Args:
            section (str): 配置节名称
            option (str): 配置项名称
            value (Union[str, int, float, bool]): 配置值

        Returns:
            bool: 设置成功返回True，失败返回False
        """
        try:
            # 确保section存在
            if not self.config.has_section(section):
                self.config.add_section(section)
                log.info(f"创建配置节: [{section}]")

            # 设置值，自动转换为字符串
            self.config.set(section, option, str(value))
            log.debug(f"设置配置值: [{section}].[{option}] = {value}")
            return True
        except Exception as e:
            log.error(f"设置配置值时出错: [{section}].[{option}], 错误: {e}")
            return False

    def remove_option(self, section: str, option: str) -> bool:
        """
        删除配置项

        Args:
            section (str): 配置节名称
            option (str): 配置项名称

        Returns:
            bool: 删除成功返回True，失败返回False
        """
        try:
            if self.config.has_section(section) and self.config.has_option(section, option):
                self.config.remove_option(section, option)
                log.info(f"删除配置项: [{section}].[{option}]")
                return True
            else:
                log.warning(f"配置项[{section}].[{option}]不存在，无需删除")
                return False
        except Exception as e:
            log.error(f"删除配置项时出错: [{section}].[{option}], 错误: {e}")
            return False

    def remove_section(self, section: str) -> bool:
        """
        删除配置节

        Args:
            section (str): 配置节名称

        Returns:
            bool: 删除成功返回True，失败返回False
        """
        try:
            if self.config.has_section(section):
                self.config.remove_section(section)
                log.info(f"删除配置节: [{section}]")
                return True
            else:
                log.warning(f"配置节[{section}]不存在，无需删除")
                return False
        except Exception as e:
            log.error(f"删除配置节时出错: [{section}], 错误: {e}")
            return False

    def has_option(self, section: str, option: str) -> bool:
        """
        检查配置项是否存在

        Args:
            section (str): 配置节名称
            option (str): 配置项名称

        Returns:
            bool: 存在返回True，不存在返回False
        """
        try:
            return self.config.has_section(section) and self.config.has_option(section, option)
        except Exception as e:
            log.error(f"检查配置项是否存在时出错: [{section}].[{option}], 错误: {e}")
            return False

    def has_section(self, section: str) -> bool:
        """
        检查配置节是否存在

        Args:
            section (str): 配置节名称

        Returns:
            bool: 存在返回True，不存在返回False
        """
        try:
            return self.config.has_section(section)
        except Exception as e:
            log.error(f"检查配置节是否存在时出错: [{section}], 错误: {e}")
            return False

    def sections(self) -> List[str]:
        """
        获取所有配置节名称

        Returns:
            List[str]: 配置节名称列表
        """
        try:
            return self.config.sections()
        except Exception as e:
            log.error(f"获取配置节列表时出错: {e}")
            return []

    def options(self, section: str) -> List[str]:
        """
        获取指定配置节下的所有配置项名称

        Args:
            section (str): 配置节名称

        Returns:
            List[str]: 配置项名称列表
        """
        try:
            if self.config.has_section(section):
                return self.config.options(section)
            else:
                log.warning(f"配置节[{section}]不存在")
                return []
        except Exception as e:
            log.error(f"获取配置项列表时出错: [{section}], 错误: {e}")
            return []

    def items(self, section: str) -> Dict[str, str]:
        """
        获取指定配置节下的所有配置项和值

        Args:
            section (str): 配置节名称

        Returns:
            Dict[str, str]: 配置项和值的字典
        """
        try:
            if self.config.has_section(section):
                return dict(self.config.items(section))
            else:
                log.warning(f"配置节[{section}]不存在")
                return {}
        except Exception as e:
            log.error(f"获取配置项和值时出错: [{section}], 错误: {e}")
            return {}


# 创建全局配置对象
conf = IniConfig()

if __name__ == '__main__':
    """
    测试代码
    """
    # 测试创建配置对象
    config = IniConfig()

    # 测试设置值
    config.set('test', 'token', '{"cs":"1"}')
    config.set('test', 'count', 100)
    config.set('test', 'enabled', True)

    # 测试获取值
    token = config.get('test', 'token')
    count = config.getint('test', 'count')
    enabled = config.getboolean('test', 'enabled')
    log.info(f"获取配置值: token={token}, count={count}, enabled={enabled}")

    # 测试检查是否存在
    has_token = config.has_option('test', 'token')
    log.info(f"配置项token是否存在: {has_token}")

    # 测试删除配置项
    config.remove_option('test', 'count')

    # 测试获取所有配置项
    items = config.items('test')
    log.info(f"test配置节下的所有配置项: {items}")

    # 测试保存
    config.save()

    # 测试全局配置对象
    global_value = conf.get('test', 'token')
    log.info(f"全局配置对象获取值: {global_value}")
