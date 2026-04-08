# -*- coding:utf-8 -*-
# @Date：2024/12/28 18:02
# @Author：wally

import os
import logging
import datetime
import colorlog

from common.handle_path import logs_path


def _get_file_handler(file_path, formatter):
    """
    获取文件日志处理器

    Args:
        file_path (str): 日志文件路径
        formatter (logging.Formatter): 日志格式化器

    Returns:
        logging.FileHandler: 文件日志处理器
    """
    try:
        # 确保日志目录存在
        log_dir = os.path.dirname(file_path)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir, exist_ok=True)

        handler = logging.FileHandler(file_path, encoding="utf-8")
        handler.setFormatter(formatter)
        return handler
    except Exception as e:
        # 如果创建文件处理器失败，记录错误并返回None
        print(f"创建日志文件处理器失败: {e}")
        return None


class MyLogger(logging.Logger):
    """
    自定义日志类，继承自logging.Logger

    功能：
    - 支持彩色控制台输出
    - 支持日志文件输出
    - 可配置日志级别
    - 支持自定义日志格式

    Attributes:
        name (str): 日志名称
        level (str): 日志级别，默认为"INFO"
        file (str): 日志文件路径，默认为None（不输出到文件）
    """

    def __init__(self, name=__name__, level="INFO", file=None):
        """
        初始化日志对象

        Args:
            name (str): 日志名称，默认为当前模块名
            level (str): 日志级别，可选值：DEBUG, INFO, WARNING, ERROR, CRITICAL
            file (str): 日志文件路径，默认为None（不输出到文件）
        """
        super().__init__(name=name, level=level)

        # 获取日志格式化器
        formatter = self._get_color_formatter()

        # 添加控制台处理器
        console_handler = self._get_console_handler(formatter)
        self.addHandler(console_handler)

        # 如果提供了文件路径，则添加文件处理器
        if file:
            file_handler = _get_file_handler(file, formatter)
            self.addHandler(file_handler)

    def _get_color_formatter(self):
        """
        获取彩色日志格式化器

        Returns:
            colorlog.ColoredFormatter: 彩色日志格式化器
        """
        # 定义不同级别日志的颜色
        log_colors = {
            'DEBUG': 'cyan',
            'INFO': 'green',
            'WARNING': 'yellow',
            'ERROR': 'red',
            'CRITICAL': 'bold_red',
        }

        # 定义日志格式
        log_format = (
            '%(log_color)s[%(name)s] [%(asctime)s] [%(levelname)s] '  # 时间、日志名、级别
            '[%(filename)s:%(lineno)d] [%(process)d:%(threadName)s] '  # 文件名、行号、进程ID、线程名
            '：%(message)s'
        )

        formatter = colorlog.ColoredFormatter(
            log_format,
            log_colors=log_colors,
            datefmt='%Y-%m-%d %H:%M:%S'  # 自定义时间格式
        )
        return formatter

    def _get_console_handler(self, formatter):
        """
        获取控制台日志处理器

        Args:
            formatter (logging.Formatter): 日志格式化器

        Returns:
            logging.StreamHandler: 控制台日志处理器
        """
        handler = logging.StreamHandler()
        handler.setFormatter(formatter)
        return handler


# 生成日志文件名
date_str = datetime.datetime.now().strftime('%Y%m%d')
log_file = os.path.join(logs_path, f'{date_str}.log')

# 创建日志实例
log = MyLogger(name="gea_log",level="INFO", file=log_file)

if __name__ == '__main__':
    # 测试日志功能
    log.debug("调试信息")
    log.info("普通信息")
    log.warning("警告信息")
    log.error("错误信息")
    log.critical("严重错误信息")
