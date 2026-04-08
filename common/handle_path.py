# -*- coding:utf-8 -*-
# @Date：2024/12/30 09:54
# @Author：wally


import os

# 项目路径
project_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 日志路径
logs_path = os.path.join(project_path, 'logs')
# 配置文件路径
conf_path = os.path.join(project_path, 'conf')
# 验证码图片路径
capt_img_path = os.path.join(os.path.join(project_path, "utils"), "img")
# 测试数据路径
yaml_path = os.path.join(project_path, "data")
# 测试报告路径
report_path = os.path.join(os.path.join(project_path, "report"), "report_dir")
# HTML报告路径
html_path = os.path.join(os.path.join(project_path, "report"), "html_dir")
# 测试用例路径
case_path = os.path.join(project_path, "TestCases")
# 表格数据
execl_path = os.path.join(project_path,"utils")

if __name__ == '__main__':
    print(case_path)
