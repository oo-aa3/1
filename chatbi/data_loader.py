import pandas as pd
import os
from typing import Dict, Any
from datetime import datetime

class DataLoader:
    def __init__(self, data_dir: str = None):
        self.data_dir = data_dir if data_dir else os.path.join(os.path.dirname(__file__), '..')
        self.products_df = None
        self.sales_df = None
        self.users_df = None
        self.activity_df = None
        self.load_all_data()

    def load_all_data(self):
        try:
            self.products_df = pd.read_excel(os.path.join(self.data_dir, '商品表.xlsx'))
            self.sales_df = pd.read_excel(os.path.join(self.data_dir, '销量表.xlsx'))
            self.users_df = pd.read_excel(os.path.join(self.data_dir, '用户表.xlsx'))
            self.activity_df = pd.read_excel(os.path.join(self.data_dir, '用户活跃表.xlsx'))
            self._preprocess_data()
            print("✅ 数据加载完成")
        except Exception as e:
            print(f"❌ 数据加载失败: {str(e)}")

    def _preprocess_data(self):
        if self.sales_df is not None:
            self.sales_df.columns = [col.strip() for col in self.sales_df.columns]
        
        if self.activity_df is not None:
            self.activity_df.columns = [col.strip() for col in self.activity_df.columns]
            self.activity_df['活跃时间'] = pd.to_datetime(self.activity_df['活跃时间'], errors='coerce')

    def get_product_info(self, product_name: str = None) -> pd.DataFrame:
        if self.products_df is None:
            return pd.DataFrame()
        if product_name:
            return self.products_df[self.products_df['product_name'] == product_name]
        return self.products_df

    def get_sales_data(self, product_name: str = None) -> pd.DataFrame:
        if self.sales_df is None:
            return pd.DataFrame()
        if product_name:
            return self.sales_df[self.sales_df['product_name'] == product_name]
        return self.sales_df

    def get_user_info(self, username: str = None) -> pd.DataFrame:
        if self.users_df is None:
            return pd.DataFrame()
        if username:
            return self.users_df[self.users_df['username'] == username]
        return self.users_df

    def get_activity_data(self, user_id: str = None) -> pd.DataFrame:
        if self.activity_df is None:
            return pd.DataFrame()
        if user_id:
            return self.activity_df[self.activity_df['用户id'] == user_id]
        return self.activity_df

    def get_total_sales_by_product(self) -> pd.DataFrame:
        if self.sales_df is None:
            return pd.DataFrame()
        
        sales_cols = [col for col in self.sales_df.columns if '销量' in col]
        self.sales_df['总销量'] = self.sales_df[sales_cols].sum(axis=1)
        return self.sales_df[['product_name', '总销量']].sort_values('总销量', ascending=False)

    def get_monthly_sales_trend(self, product_name: str = None) -> pd.DataFrame:
        if self.sales_df is None:
            return pd.DataFrame()
        
        sales_cols = [col for col in self.sales_df.columns if '销量' in col]
        
        if product_name:
            df = self.sales_df[self.sales_df['product_name'] == product_name]
            if df.empty:
                return pd.DataFrame()
            monthly_data = df[sales_cols].T
            monthly_data.columns = ['销量']
            monthly_data['月份'] = [col.replace('销量', '') for col in sales_cols]
            return monthly_data[['月份', '销量']]
        else:
            total_monthly = self.sales_df[sales_cols].sum()
            monthly_data = pd.DataFrame({'月份': [col.replace('销量', '') for col in sales_cols], '销量': total_monthly.values})
            return monthly_data

    def get_user_activity_summary(self, user_id: str = None) -> Dict[str, Any]:
        if self.activity_df is None:
            return {}
        
        if user_id:
            df = self.activity_df[self.activity_df['用户id'] == user_id]
        else:
            df = self.activity_df
        
        if df.empty:
            return {}
        
        return {
            '总活跃次数': len(df),
            '总活跃时长(分钟)': df['活跃时长/分钟'].sum(),
            '平均活跃时长(分钟)': round(df['活跃时长/分钟'].mean(), 2),
            '最大活跃时长(分钟)': df['活跃时长/分钟'].max(),
            '最小活跃时长(分钟)': df['活跃时长/分钟'].min(),
            '活跃日期范围': f"{df['活跃时间'].min().strftime('%Y-%m-%d')} 至 {df['活跃时间'].max().strftime('%Y-%m-%d')}"
        }

    def get_top_selling_products(self, n: int = 5) -> pd.DataFrame:
        total_sales = self.get_total_sales_by_product()
        return total_sales.head(n)

    def get_all_table_names(self) -> list:
        return ['商品表', '销量表', '用户表', '用户活跃表']

    def get_table_schema(self, table_name: str) -> str:
        schemas = {
            '商品表': {
                'columns': [
                    {'name': 'product_no', 'type': 'str', 'description': '商品编号'},
                    {'name': 'product_name', 'type': 'str', 'description': '商品名称'},
                    {'name': 'product_price', 'type': 'float', 'description': '商品价格'}
                ]
            },
            '销量表': {
                'columns': [
                    {'name': 'product_name', 'type': 'str', 'description': '商品名称'},
                    {'name': '1月销量', 'type': 'int', 'description': '1月销量'},
                    {'name': '2月销量', 'type': 'int', 'description': '2月销量'},
                    {'name': '3月销量', 'type': 'int', 'description': '3月销量'},
                    {'name': '4月销量', 'type': 'int', 'description': '4月销量'},
                    {'name': '5月销量', 'type': 'int', 'description': '5月销量'},
                    {'name': '6月销量', 'type': 'int', 'description': '6月销量'},
                    {'name': '7月销量', 'type': 'int', 'description': '7月销量'},
                    {'name': '8月销量', 'type': 'int', 'description': '8月销量'},
                    {'name': '9月销量', 'type': 'int', 'description': '9月销量'},
                    {'name': '10月销量', 'type': 'int', 'description': '10月销量'},
                    {'name': '11月销量', 'type': 'int', 'description': '11月销量'},
                    {'name': '12月销量', 'type': 'int', 'description': '12月销量'}
                ]
            },
            '用户表': {
                'columns': [
                    {'name': 'userid', 'type': 'str', 'description': '用户ID'},
                    {'name': 'username', 'type': 'str', 'description': '用户名'},
                    {'name': 'register_date', 'type': 'date', 'description': '注册日期'},
                    {'name': 'self_description', 'type': 'str', 'description': '个人描述'},
                    {'name': 'occupation', 'type': 'str', 'description': '职业'}
                ]
            },
            '用户活跃表': {
                'columns': [
                    {'name': '用户id', 'type': 'str', 'description': '用户ID'},
                    {'name': '活跃时间', 'type': 'datetime', 'description': '活跃时间'},
                    {'name': '活跃时长/分钟', 'type': 'int', 'description': '活跃时长(分钟)'}
                ]
            }
        }
        return schemas.get(table_name, {})