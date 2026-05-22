import os
import json
import uuid
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from typing import Dict, Any, Optional
from data_loader import DataLoader

data_loader = DataLoader()
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), 'output')
os.makedirs(OUTPUT_DIR, exist_ok=True)

def get_product_info(product_name: Optional[str] = None) -> str:
    """
    获取商品信息
    :param product_name: 商品名称，可选，不传则返回所有商品
    :return: 商品信息描述
    """
    df = data_loader.get_product_info(product_name)
    if df.empty:
        return f"未找到商品: {product_name}" if product_name else "商品表为空"
    
    result = "商品信息:\n"
    for _, row in df.iterrows():
        result += f"编号: {row['product_no']}, 名称: {row['product_name']}, 价格: {row['product_price']}元\n"
    return result

def get_top_selling_products(top_n: int = 5) -> str:
    """
    获取销量最高的商品
    :param top_n: 返回前N个商品，默认5个
    :return: 销量排名信息
    """
    df = data_loader.get_top_selling_products(top_n)
    if df.empty:
        return "未找到销量数据"
    
    result = f"销量排名前{top_n}的商品:\n"
    for idx, (_, row) in enumerate(df.iterrows(), 1):
        result += f"{idx}. {row['product_name']}: 总销量 {row['总销量']}\n"
    return result

def get_monthly_sales_trend(product_name: Optional[str] = None) -> str:
    """
    获取月度销量趋势
    :param product_name: 商品名称，可选，不传则返回所有商品总销量趋势
    :return: 月度销量趋势描述
    """
    df = data_loader.get_monthly_sales_trend(product_name)
    if df.empty:
        return f"未找到商品 '{product_name}' 的销量数据" if product_name else "未找到销量数据"
    
    result = f"{'【' + product_name + '】' if product_name else '【全部商品】'}月度销量趋势:\n"
    for _, row in df.iterrows():
        result += f"{row['月份']}: {row['销量']}\n"
    return result

def get_user_info(username: Optional[str] = None) -> str:
    """
    获取用户信息
    :param username: 用户名，可选，不传则返回所有用户
    :return: 用户信息描述
    """
    df = data_loader.get_user_info(username)
    if df.empty:
        return f"未找到用户: {username}" if username else "用户表为空"
    
    result = "用户信息:\n"
    for _, row in df.iterrows():
        result += f"ID: {row['userid']}, 用户名: {row['username']}, 注册日期: {row['register_date'].strftime('%Y-%m-%d')}, 职业: {row['occupation']}, 描述: {row['self_description']}\n"
    return result

def get_user_activity_summary(user_id: Optional[str] = None) -> str:
    """
    获取用户活跃度统计
    :param user_id: 用户ID，可选，不传则返回所有用户汇总
    :return: 用户活跃度统计描述
    """
    summary = data_loader.get_user_activity_summary(user_id)
    if not summary:
        return f"未找到用户 '{user_id}' 的活跃数据" if user_id else "未找到活跃数据"
    
    result = f"{'【用户' + user_id + '】' if user_id else '【全部用户】'}活跃度统计:\n"
    for key, value in summary.items():
        result += f"{key}: {value}\n"
    return result

def get_table_names() -> str:
    """
    获取所有数据表名称
    :return: 数据表名称列表
    """
    tables = data_loader.get_all_table_names()
    return "可用的数据表:\n" + "\n".join([f"- {table}" for table in tables])

def get_table_structure(table_name: str) -> str:
    """
    获取指定表的结构信息
    :param table_name: 表名
    :return: 表结构描述
    """
    schema = data_loader.get_table_schema(table_name)
    if not schema:
        return f"未找到表: {table_name}"
    
    result = f"表结构: {table_name}\n"
    if 'columns' in schema:
        for col in schema['columns']:
            result += f"  - {col['name']} ({col['type']}): {col['description']}\n"
    return result

def plot_sales_bar_chart(product_name: Optional[str] = None) -> str:
    """
    绘制销量柱状图
    :param product_name: 商品名称，可选，不传则绘制所有商品总销量对比
    :return: 生成的图表路径
    """
    if product_name:
        df = data_loader.get_monthly_sales_trend(product_name)
        if df.empty:
            return f"未找到商品 '{product_name}' 的销量数据"
        
        plt.figure(figsize=(10, 6))
        plt.bar(df['月份'], df['销量'], color='skyblue')
        plt.title(f'{product_name} 月度销量趋势', fontsize=14)
        plt.xlabel('月份', fontsize=12)
        plt.ylabel('销量', fontsize=12)
        plt.grid(axis='y', linestyle='--', alpha=0.7)
    else:
        df = data_loader.get_total_sales_by_product()
        if df.empty:
            return "未找到销量数据"
        
        plt.figure(figsize=(10, 6))
        plt.bar(df['product_name'], df['总销量'], color='skyblue')
        plt.title('各商品总销量对比', fontsize=14)
        plt.xlabel('商品名称', fontsize=12)
        plt.ylabel('总销量', fontsize=12)
        plt.xticks(rotation=45)
        plt.grid(axis='y', linestyle='--', alpha=0.7)
    
    plt.tight_layout()
    image_name = f"sales_chart_{uuid.uuid4().hex[:8]}.png"
    image_path = os.path.join(OUTPUT_DIR, image_name)
    plt.savefig(image_path, dpi=300)
    plt.close()
    
    return f"销量图表已生成: {image_path}"

def plot_sales_pie_chart() -> str:
    """
    绘制销量占比饼图
    :return: 生成的图表路径
    """
    df = data_loader.get_total_sales_by_product()
    if df.empty:
        return "未找到销量数据"
    
    plt.figure(figsize=(8, 8))
    plt.pie(df['总销量'], labels=df['product_name'], autopct='%1.1f%%', startangle=90)
    plt.title('各商品销量占比', fontsize=14)
    plt.axis('equal')
    
    image_name = f"sales_pie_{uuid.uuid4().hex[:8]}.png"
    image_path = os.path.join(OUTPUT_DIR, image_name)
    plt.savefig(image_path, dpi=300)
    plt.close()
    
    return f"销量占比饼图已生成: {image_path}"

def calculate_correlation(column1: str, column2: str) -> str:
    """
    计算两个数值列的相关性
    :param column1: 第一列名称
    :param column2: 第二列名称
    :return: 相关性分析结果
    """
    try:
        sales_df = data_loader.get_sales_data()
        if sales_df.empty:
            return "未找到数据"
        
        if column1 not in sales_df.columns or column2 not in sales_df.columns:
            return f"列名不存在，可用列: {', '.join(sales_df.columns)}"
        
        col1_data = sales_df[column1]
        col2_data = sales_df[column2]
        
        if not pd.api.types.is_numeric_dtype(col1_data) or not pd.api.types.is_numeric_dtype(col2_data):
            return "两列都必须是数值类型"
        
        correlation = col1_data.corr(col2_data)
        result = f"{column1} 与 {column2} 的相关系数: {correlation:.4f}\n"
        
        if correlation > 0.7:
            result += "强正相关"
        elif correlation > 0.3:
            result += "中等正相关"
        elif correlation > -0.3:
            result += "弱相关或无相关"
        elif correlation > -0.7:
            result += "中等负相关"
        else:
            result += "强负相关"
        
        return result
    except Exception as e:
        return f"计算相关性时出错: {str(e)}"

def run_python_script(script_code: str) -> str:
    """
    执行Python代码
    :param script_code: Python代码字符串
    :return: 执行结果
    """
    try:
        execution_env = globals().copy()
        execution_env.update({
            'plt': plt,
            'np': np,
            'pd': __import__('pandas'),
            'data_loader': data_loader,
            '__name__': '__main__'
        })
        
        try:
            result = eval(script_code, execution_env)
            if plt.get_fignums():
                image_name = f"script_plot_{uuid.uuid4().hex[:8]}.png"
                image_path = os.path.join(OUTPUT_DIR, image_name)
                plt.savefig(image_path, dpi=300)
                plt.close('all')
                return f"代码执行成功，生成图表: {image_path}"
            return f"执行结果: {result}"
        except SyntaxError:
            pass
        
        exec(script_code, execution_env)
        
        if plt.get_fignums():
            image_name = f"script_plot_{uuid.uuid4().hex[:8]}.png"
            image_path = os.path.join(OUTPUT_DIR, image_name)
            plt.savefig(image_path, dpi=300)
            plt.close('all')
            return f"代码执行成功，生成图表: {image_path}"
        
        return "代码执行完成"
    except Exception as e:
        plt.close('all')
        return f"执行失败: {str(e)}"

tools_list = [
    {
        "name": "get_product_info",
        "description": "获取商品信息，可指定商品名称查询单个商品",
        "parameters": {
            "product_name": {"type": "string", "description": "商品名称", "required": False}
        }
    },
    {
        "name": "get_top_selling_products",
        "description": "获取销量最高的商品排名",
        "parameters": {
            "top_n": {"type": "integer", "description": "返回前N个商品", "required": False}
        }
    },
    {
        "name": "get_monthly_sales_trend",
        "description": "获取月度销量趋势数据",
        "parameters": {
            "product_name": {"type": "string", "description": "商品名称", "required": False}
        }
    },
    {
        "name": "get_user_info",
        "description": "获取用户信息",
        "parameters": {
            "username": {"type": "string", "description": "用户名", "required": False}
        }
    },
    {
        "name": "get_user_activity_summary",
        "description": "获取用户活跃度统计信息",
        "parameters": {
            "user_id": {"type": "string", "description": "用户ID", "required": False}
        }
    },
    {
        "name": "get_table_names",
        "description": "获取所有可用的数据表名称",
        "parameters": {}
    },
    {
        "name": "get_table_structure",
        "description": "获取指定数据表的结构信息",
        "parameters": {
            "table_name": {"type": "string", "description": "表名", "required": True}
        }
    },
    {
        "name": "plot_sales_bar_chart",
        "description": "绘制销量柱状图，可指定商品名称",
        "parameters": {
            "product_name": {"type": "string", "description": "商品名称", "required": False}
        }
    },
    {
        "name": "plot_sales_pie_chart",
        "description": "绘制销量占比饼图",
        "parameters": {}
    },
    {
        "name": "run_python_script",
        "description": "执行Python代码，支持计算和绘图",
        "parameters": {
            "script_code": {"type": "string", "description": "Python代码", "required": True}
        }
    }
]

import pandas as pd