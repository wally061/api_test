# -*- coding:utf-8 -*-
# @Date：2025/3/18 20:11
# @Author：wally

import pymysql
from pymysql.cursors import DictCursor
from typing import Optional, Any
from common.conf import conf


class MySQLDB:
    def __init__(self, database=None):
        if database:
            database = database
        else:
            database = conf.get("dev_mysql", "database")
        self.conn_params = {
            'host': conf.get("dev_mysql", "host"),
            'user': conf.get("dev_mysql", "user"),
            'password': conf.get("dev_mysql", "password"),
            'database': database,
            'port': conf.getint("dev_mysql", "port"),
            'charset': 'utf8mb4',
            'cursorclass': DictCursor  # 返回字典格式结果
        }
        self.connection: Optional[pymysql.Connection] = None
        self.cursor: Optional[pymysql.cursors.Cursor] = None

    def __enter__(self):
        """上下文管理器入口"""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """上下文管理器出口"""
        self.close()

    def connect(self):
        """建立数据库连接"""
        try:
            self.connection = pymysql.connect(**self.conn_params)
            self.cursor = self.connection.cursor()
        except pymysql.Error as e:
            raise ConnectionError(f"数据库连接失败: {e}") from e

    def close(self):
        """关闭连接"""
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()

    def execute_query(self, sql: str, params: Optional[tuple] = None) -> tuple[tuple[Any, ...], ...]:
        """
        执行查询语句
        :param sql: SQL语句
        :param params: 查询参数
        :return: 查询结果列表
        """
        try:
            self.cursor.execute(sql, params or ())
            return self.cursor.fetchall()
        except pymysql.Error as e:
            raise RuntimeError(f"查询执行失败: {e}") from e

    def execute_update(self, sql: str, params: Optional[tuple] = None) -> int:
        """
        执行更新操作（INSERT/UPDATE/DELETE）
        :param sql: SQL语句
        :param params: 参数
        :return: 受影响的行数
        """
        try:
            affected_rows = self.cursor.execute(sql, params or ())
            return affected_rows
        except pymysql.Error as e:
            self.connection.rollback()
            raise RuntimeError(f"更新操作失败: {e}") from e

    def commit(self):
        """提交事务"""
        if self.connection:
            self.connection.commit()

    def rollback(self):
        """回滚事务"""
        if self.connection:
            self.connection.rollback()


# 使用示例
if __name__ == "__main__":
    try:
        with MySQLDB() as db:
            # 查询示例
            results = db.execute_query("SELECT id FROM `t_organization_apply` WHERE `status` =1")
            print(results)
    except Exception as e:
        print(f"数据库操作异常: {e}")

