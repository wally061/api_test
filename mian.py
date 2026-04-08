# import os
# import pytest
# import subprocess
# from typing import Optional
# from common.handle_path import case_path,report_path,html_path
#
#
# def run_allure(
#         clean: bool = True,
#         serve_port: Optional[int] = None
# ):
#     """封装Allure全流程执行
#
#     Args:
#         test_path: 测试用例路径
#         report_dir: Allure原始数据目录
#         html_dir: HTML报告输出目录
#         clean: 是否清理历史报告
#         serve_port: 服务端口号
#     """
#     # 运行pytest收集测试数据
#     pytest_args = [
#         "-v",
#         "--alluredir", report_path,
#         case_path
#     ]
#     if clean:
#         pytest_args.insert(1, "--clean-alluredir")
#
#     pytest.main(pytest_args)
#
#     # 生成HTML报告
#     generate_cmd = [
#         "allure", "generate",
#         report_path,
#         "-o", html_path,
#         "--clean"
#     ]
#     subprocess.run(generate_cmd, check=True)
#
#     # 启动服务
#     if serve_port:
#         serve_cmd = [
#             "allure", "serve",
#             report_path,
#             "--port", str(serve_port)
#         ]
#     else:
#         serve_cmd = ["allure", "serve", report_path]
#
#     subprocess.run(serve_cmd)
#
#
# if __name__ == "__main__":
#     # 示例调用
#     run_allure()

import os
import subprocess
from common.handle_path import case_path,report_path,html_path

def run_tests_with_allure():
    """一键执行测试并生成Allure报告"""
    # 生成原始测试数据
    subprocess.run(f"pytest {case_path} --alluredir={report_path}/raw", shell=True)
    # 生成HTML报告
    subprocess.run(f"allure generate {report_path}/raw -o {report_path}/html --clean", shell=True)
    # 自动打开报告
    subprocess.run(f"allure open {report_path}/html", shell=True)

if __name__ == "__main__":
    run_tests_with_allure()

