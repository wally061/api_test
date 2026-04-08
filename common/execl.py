# -*- coding:utf-8 -*-
# @Date：2025/9/29 16:58
# @Author：wally

import pandas as pd
from openpyxl import load_workbook
from pathlib import Path
from typing import List, Dict, Union, Literal, Optional
from common.handle_path import execl_path
from common.log import log

# 使用Path类处理文件路径
excel_file_path = Path(execl_path) / "data.xlsx"


class ExcelDataProcessor:
    """
    Excel数据处理器，用于管理和操作Excel数据文件。

    主要功能包括：
    - 读取指定环境的数据
    - 写入数据到指定环境
    - 修改指定环境的数据
    - 支持多种数据操作模式（append/replace/update）
    """

    def __init__(self):
        """初始化Excel处理器，创建数据文件和默认工作表"""
        self.file_path = str(excel_file_path)
        if not excel_file_path.exists():
            # 确保目录存在
            excel_file_path.parent.mkdir(parents=True, exist_ok=True)
            with pd.ExcelWriter(self.file_path) as writer:
                pd.DataFrame().to_excel(writer, sheet_name="测试数据", index=False)
            log.info(f"创建新的Excel文件: {self.file_path}")
        else:
            log.info(f"使用现有Excel文件: {self.file_path}")

    def _validate_read_params(
            self,
            env_name: str,
            filter_column: Optional[str],
            filter_value: Optional[str],
            limit: Optional[int]
    ) -> bool:
        """
        验证读取数据的参数

        Args:
            env_name: 环境名称
            filter_column: 过滤列名
            filter_value: 过滤值
            limit: 读取数量限制

        Returns:
            验证是否通过
        """
        if not env_name:
            log.error("读取数据失败: 环境名称不能为空")
            return False

        if limit is not None and limit <= 0:
            log.error("读取数据失败: 限制数量必须大于0")
            return False

        if (filter_column and not filter_value) or (not filter_column and filter_value):
            log.error("读取数据失败: 过滤列名和过滤值必须同时提供")
            return False

        return True

    def read_data(
            self,
            env_name: str,
            to_dict: bool = True,
            filter_column: Optional[str] = None,
            filter_value: Optional[str] = None,
            limit: Optional[int] = None
    ) -> Union[List[Dict[str, Union[str, int, float, bool, None]]], pd.DataFrame]:
        """
        读取指定环境数据

        Args:
            env_name: 环境名称（对应excel工作表名称）
            to_dict: 是否返回字典列表格式，默认为True
            filter_column: 过滤列名，可选
            filter_value: 过滤值，可选
            limit: 读取数量限制，可选

        Returns:
            字典列表或DataFrame格式的数据集

        Raises:
            FileNotFoundError: 当Excel文件不存在时
            ValueError: 当环境名称不存在或参数错误时
            pd.errors.EmptyDataError: 当环境数据为空时
        """
        # 参数验证
        if not self._validate_read_params(env_name, filter_column, filter_value, limit):
            return [] if to_dict else pd.DataFrame()

        try:
            df = pd.read_excel(self.file_path, sheet_name=env_name)
            log.info(f"成功读取环境 {env_name} 的数据，共 {len(df)} 条记录")

            if filter_column and filter_value:
                df = df[df[filter_column].astype(str) == str(filter_value)]
                log.info(f"过滤后剩余 {len(df)} 条记录")

            if limit and len(df) > limit:
                df = df.head(limit)
                log.info(f"限制后返回 {len(df)} 条记录")

            return df.to_dict('records') if to_dict else df

        except FileNotFoundError:
            log.error(f"Excel文件不存在: {self.file_path}")
            return [] if to_dict else pd.DataFrame()
        except pd.errors.EmptyDataError:
            log.warning(f"环境 {env_name} 数据为空")
            return [] if to_dict else pd.DataFrame()
        except ValueError as e:
            if "No sheet named" in str(e):
                log.error(f"环境 {env_name} 不存在")
            else:
                log.error(f"读取 {env_name} 环境数据失败: {str(e)}")
            return [] if to_dict else pd.DataFrame()
        except Exception as e:
            log.error(f"读取 {env_name} 环境数据失败: {str(e)}")
            return [] if to_dict else pd.DataFrame()

    def _validate_write_params(
            self,
            env_name: str,
            new_data: Union[List[Dict], pd.DataFrame],
            key_column: Optional[str],
            merge_mode: Literal['append', 'replace', 'update']
    ) -> bool:
        """
        验证写入数据的参数

        Args:
            env_name: 环境名称
            new_data: 新数据
            key_column: 关键字列名
            merge_mode: 合并模式

        Returns:
            验证是否通过
        """
        if not env_name:
            log.error("写入数据失败: 环境名称不能为空")
            return False

        if not new_data:
            log.error("写入数据失败: 新数据不能为空")
            return False

        # 验证合并模式
        valid_merge_modes = ['append', 'replace', 'update']
        if merge_mode not in valid_merge_modes:
            log.error(f"写入数据失败: 无效的合并模式 {merge_mode}，必须是 {valid_merge_modes} 之一")
            return False

        # 验证update模式必须提供key_column
        if merge_mode == 'update' and not key_column:
            log.error("写入数据失败: update模式必须提供关键字列")
            return False

        return True

    def write_data(
            self,
            env_name: str,
            new_data: Union[List[Dict[str, Union[str, int, float, bool, None]]], pd.DataFrame],
            key_column: Optional[str] = None,
            merge_mode: Literal['append', 'replace', 'update'] = 'append'
    ) -> bool:
        """
        写入数据到指定环境

        Args:
            env_name: 环境名称（对应excel工作表名称）
            new_data: 新数据，可以是字典列表或DataFrame
            key_column: 关键字列名，用于update模式的数据合并
            merge_mode: 合并模式，可选择为'append'、'replace'、'update'，默认为'append'

        Returns:
            是否写入成功

        Raises:
            PermissionError: 当没有文件写入权限时
            ValueError: 当参数错误时
            pd.errors.ExcelWriterException: 当Excel写入错误时
        """
        # 参数验证
        if not self._validate_write_params(env_name, new_data, key_column, merge_mode):
            return False

        try:
            if isinstance(new_data, list):
                new_data = pd.DataFrame(new_data)

            # 检查数据是否为空
            if new_data.empty:
                log.error(f"写入 {env_name} 环境数据失败: 数据为空")
                return False

            # 确保文件路径有效
            file_path = Path(self.file_path)
            if not file_path.parent.exists():
                file_path.parent.mkdir(parents=True, exist_ok=True)

            # 优化性能：根据不同模式采用不同策略
            if merge_mode == 'replace':
                # 直接替换模式，不需要获取现有数据
                try:
                    writer = pd.ExcelWriter(
                        self.file_path,
                        engine='openpyxl',
                        mode='a',
                        if_sheet_exists='replace'
                    )
                    new_data.to_excel(writer, sheet_name=env_name[:31], index=False)
                    writer.close()
                    log.info(f"写入 {env_name} 环境数据成功，替换模式")
                except Exception as e:
                    log.error(f"ExcelWriter初始化失败: {str(e)}")
                    # 尝试创建新文件
                    writer = pd.ExcelWriter(self.file_path, engine='openpyxl', mode='w')
                    new_data.to_excel(writer, sheet_name=env_name[:31], index=False)
                    writer.close()
                    log.info(f"创建新Excel文件并写入 {env_name} 环境数据成功，替换模式")
            else:
                # 尝试读取现有数据
                try:
                    existing = pd.read_excel(self.file_path, sheet_name=env_name)
                    log.info(f"读取到环境 {env_name} 现有数据，共 {len(existing)} 条记录")

                    if merge_mode == 'update' and key_column and not existing.empty:
                        # 检查key_column是否存在于数据中
                        if key_column not in new_data.columns:
                            log.error(f"写入 {env_name} 环境数据失败: 关键字列 {key_column} 不存在于新数据中")
                            return False
                        # 只更新需要的数据，避免不必要的合并
                        merged = existing.set_index(key_column).combine_first(
                            new_data.set_index(key_column)
                        ).reset_index()
                        log.info(f"更新后的数据共 {len(merged)} 条记录")
                    else:  # append模式
                        merged = pd.concat([existing, new_data], ignore_index=True)
                        log.info(f"追加后的数据共 {len(merged)} 条记录")
                except ValueError as e:
                    # 如果sheet不存在，直接写入新数据
                    merged = new_data
                    log.info(f"环境 {env_name} 不存在，将创建新工作表")
                except Exception as e:
                    # 如果文件不存在或其他错误，直接写入新数据
                    merged = new_data
                    log.warning(f"读取现有数据失败，将创建新数据: {str(e)}")

                try:
                    writer = pd.ExcelWriter(
                        self.file_path,
                        engine='openpyxl',
                        mode='a',
                        if_sheet_exists='replace'
                    )
                    merged.to_excel(writer, sheet_name=env_name[:31], index=False)
                    writer.close()
                    log.info(f"写入 {env_name} 环境数据成功，{merge_mode} 模式")
                except Exception as e:
                    log.error(f"ExcelWriter初始化失败: {str(e)}")
                    # 尝试创建新文件
                    writer = pd.ExcelWriter(self.file_path, engine='openpyxl', mode='w')
                    merged.to_excel(writer, sheet_name=env_name[:31], index=False)
                    writer.close()
                    log.info(f"创建新Excel文件并写入 {env_name} 环境数据成功，{merge_mode} 模式")
            return True

        except PermissionError:
            log.error(f"写入 {env_name} 环境数据失败: 没有文件写入权限 {self.file_path}")
            return False
        except ValueError as e:
            log.error(f"写入 {env_name} 环境数据失败: 值错误 - {str(e)}")
            return False
        except pd.errors.ExcelWriterException as e:
            log.error(f"写入 {env_name} 环境数据失败: Excel写入错误 - {str(e)}")
            return False
        except Exception as e:
            log.error(f"写入 {env_name} 环境数据失败: {str(type(e).__name__)} - {str(e)}")
            return False

    def _validate_modify_params(
            self,
            env_name: str,
            key_column: str,
            key_value: str,
            modifications: Dict[str, Union[str, int, float, bool, None]]
    ) -> bool:
        """
        验证修改数据的参数

        Args:
            env_name: 环境名称
            key_column: 关键字列名
            key_value: 关键字值
            modifications: 修改内容字典

        Returns:
            验证是否通过
        """
        if not env_name:
            log.error("修改数据失败: 环境名称不能为空")
            return False

        if not key_column:
            log.error("修改数据失败: 关键字列名不能为空")
            return False

        if not key_value:
            log.error("修改数据失败: 关键字值不能为空")
            return False

        if not modifications:
            log.error("修改数据失败: 修改内容不能为空")
            return False

        if not isinstance(modifications, dict):
            log.error("修改数据失败: 修改内容必须是字典类型")
            return False

        return True

    def modify_data(
            self,
            env_name: str,
            key_column: str,
            key_value: str,
            modifications: Dict[str, Union[str, int, float, bool, None]]
    ) -> bool:
        """
        修改指定环境数据

        Args:
            env_name: 环境名称（对应excel工作表名称）
            key_column: 关键字列名，用于定位要修改的记录
            key_value: 关键字值，用于定位要修改的记录
            modifications: 修改内容字典，格式为{列名:新值}

        Returns:
            是否修改成功

        Raises:
            FileNotFoundError: 当Excel文件不存在时
            PermissionError: 当没有文件写入权限时
            ValueError: 当参数错误或环境/列不存在时
        """
        # 参数验证
        if not self._validate_modify_params(env_name, key_column, key_value, modifications):
            return False

        try:
            # 检查文件是否存在
            if not Path(self.file_path).exists():
                log.error(f"修改 {env_name} 环境数据失败: Excel文件不存在 {self.file_path}")
                return False

            # 检查文件是否为有效的Excel文件
            if not self.file_path.endswith(('.xlsx', '.xlsm')):
                log.error(f"修改 {env_name} 环境数据失败: 文件不是有效的Excel文件 {self.file_path}")
                return False

            # 尝试打开工作簿
            wb = load_workbook(self.file_path)

            # 检查环境是否存在
            if env_name not in wb.sheetnames:
                log.error(f"修改 {env_name} 环境数据失败: 环境 {env_name} 不存在")
                wb.close()
                return False

            ws = wb[env_name]
            headers = [cell.value for cell in ws[1]]

            # 检查关键字列是否存在
            if key_column not in headers:
                log.error(f"修改 {env_name} 环境数据失败: 关键字列 {key_column} 不存在")
                wb.close()
                return False

            key_index = headers.index(key_column)

            # 检查修改的列是否存在
            for col in modifications.keys():
                if col not in headers:
                    log.error(f"修改 {env_name} 环境数据失败: 列 {col} 不存在")
                    wb.close()
                    return False

            modified = False
            for row in ws.iter_rows(min_row=2):
                if str(row[key_index].value) == str(key_value):
                    for col, val in modifications.items():
                        row[headers.index(col)].value = val
                    modified = True
                    log.info(f"成功修改环境 {env_name} 中关键字 {key_column}={key_value} 的记录")
                    break  # 只修改第一条匹配的记录

            if modified:
                wb.save(self.file_path)
            else:
                log.warning(f"未找到环境 {env_name} 中关键字 {key_column}={key_value} 的记录")

            wb.close()
            return modified

        except FileNotFoundError:
            log.error(f"修改 {env_name} 环境数据失败: Excel文件不存在 {self.file_path}")
            return False
        except PermissionError:
            log.error(f"修改 {env_name} 环境数据失败: 没有文件写入或读取权限 {self.file_path}")
            return False
        except ValueError as e:
            log.error(f"修改 {env_name} 环境数据失败: 值错误 - {str(e)}")
            return False
        except Exception as e:
            log.error(f"修改 {env_name} 环境数据失败: {str(type(e).__name__)} - {str(e)}")
            log.error(f"错误详情: 环境={env_name}, 关键字列={key_column}, 关键字值={key_value}")
            return False


if __name__ == "__main__":
    """使用示例"""
    processor = ExcelDataProcessor()

    # 测试数据
    test_data = [
        {
            "user_id": "896399362917629952",
            "Uid": "GEA320314472",
            "address": "gea1fhhg7y5r8x7utr5fhsy25afzkkn00jhslf8707",
            "account": 186123456748,
            "private_key": "xxxxxxxxxxxxxx",
            "status": "WAIT_AUDIT"
        }
    ]

    # 写入数据
    processor.write_data("DEV", test_data, key_column="Uid")

    # # 读取数据
    # print("开发环境数据:", processor.read_data("dev"))
    # print("生产环境前1条数据:", processor.read_data("prod", limit=1))
    # print("按ID过滤:", processor.read_data("dev", filter_column="id", filter_value=1))
    #
    # # 修改数据
    # processor.modify_data("dev", "id", 1, {"score": 90})
    #
    # # 更新数据
    # update_data = [{"id": 1, "name": "Alice", "score": 95, "env": "dev"}]
    # processor.write_data("dev", update_data, key_column="id", merge_mode="update")
    #
    # print("开发环境数据:", processor.read_data("dev"))
    # print("生产环境前1条数据:", processor.read_data("prod", limit=1))
    # print("按ID过滤:", processor.read_data("dev", filter_column="id", filter_value=1))