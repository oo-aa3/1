import streamlit as st
import pandas as pd
import os
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# 添加当前目录到路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 数据加载器类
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
            st.session_state['data_loaded'] = True
            st.session_state['load_error'] = None
        except Exception as e:
            st.session_state['data_loaded'] = False
            st.session_state['load_error'] = str(e)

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

    def get_user_activity_summary(self, user_id: str = None) -> dict:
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

# Mock AI 分析器
class MockAIAnalyzer:
    def __init__(self):
        self.tool_mapping = {
            "销量最高": "get_top_selling_products",
            "哪个商品销量最高": "get_top_selling_products",
            "商品排名": "get_top_selling_products",
            "卖得最好": "get_top_selling_products",
            "商品信息": "get_product_info",
            "商品价格": "get_product_info",
            "月度销量": "get_monthly_sales_trend",
            "销量趋势": "get_monthly_sales_trend",
            "用户信息": "get_user_info",
            "用户资料": "get_user_info",
            "用户活跃": "get_user_activity_summary",
            "活跃度": "get_user_activity_summary",
            "柱状图": "plot_bar_chart",
            "饼图": "plot_pie_chart",
            "图表": "plot_bar_chart",
            "分析报告": "generate_report",
            "报告": "generate_report",
        }
    
    def analyze(self, question: str, data_loader: DataLoader):
        """分析用户问题并返回结果"""
        question_lower = question.lower()
        
        for keyword, tool_name in self.tool_mapping.items():
            if keyword in question or keyword.lower() in question_lower:
                return self._call_tool(tool_name, question, data_loader)
        
        return self._general_response(question, data_loader)
    
    def _call_tool(self, tool_name, question, data_loader):
        """调用对应工具"""
        if tool_name == "get_top_selling_products":
            df = data_loader.get_total_sales_by_product()
            if df.empty:
                return {"type": "text", "content": "未找到销量数据"}
            
            result = "📊 **销量排名**\n\n"
            for idx, (_, row) in enumerate(df.head(10).iterrows(), 1):
                result += f"{idx}. **{row['product_name']}**: {row['总销量']} 件\n"
            return {"type": "text", "content": result}
        
        elif tool_name == "get_product_info":
            product_name = self._extract_product_name(question)
            df = data_loader.get_product_info(product_name)
            
            if df.empty:
                df = data_loader.get_product_info()
                if df.empty:
                    return {"type": "text", "content": "未找到商品数据"}
                result = "📦 **商品列表**\n\n"
                for _, row in df.iterrows():
                    result += f"- **{row['product_name']}**: ¥{row['product_price']}\n"
                return {"type": "text", "content": result}
            
            result = f"📦 **商品信息 - {product_name}**\n\n"
            for _, row in df.iterrows():
                result += f"- 编号: {row['product_no']}\n"
                result += f"- 价格: ¥{row['product_price']}\n"
            return {"type": "text", "content": result}
        
        elif tool_name == "get_monthly_sales_trend":
            product_name = self._extract_product_name(question)
            df = data_loader.get_monthly_sales_trend(product_name)
            
            if df.empty:
                return {"type": "text", "content": "未找到销量趋势数据"}
            
            return {"type": "chart", "chart_type": "line", "data": df, "title": f"{product_name if product_name else '全部商品'}月度销量趋势"}
        
        elif tool_name == "get_user_info":
            username = self._extract_username(question)
            df = data_loader.get_user_info(username)
            
            if df.empty:
                df = data_loader.get_user_info()
                if df.empty:
                    return {"type": "text", "content": "未找到用户数据"}
                result = "👥 **用户列表**\n\n"
                for _, row in df.iterrows():
                    result += f"- **{row['username']}** ({row['occupation']})\n"
                return {"type": "text", "content": result}
            
            result = f"👤 **用户信息 - {username}**\n\n"
            for _, row in df.iterrows():
                result += f"- ID: {row['userid']}\n"
                result += f"- 职业: {row['occupation']}\n"
                result += f"- 注册日期: {row['register_date'].strftime('%Y-%m-%d')}\n"
                result += f"- 个人描述: {row['self_description']}\n"
            return {"type": "text", "content": result}
        
        elif tool_name == "get_user_activity_summary":
            summary = data_loader.get_user_activity_summary()
            if not summary:
                return {"type": "text", "content": "未找到用户活跃数据"}
            
            result = "📈 **用户活跃度统计**\n\n"
            for key, value in summary.items():
                result += f"- {key}: {value}\n"
            return {"type": "text", "content": result}
        
        elif tool_name == "plot_bar_chart":
            product_name = self._extract_product_name(question)
            df = data_loader.get_monthly_sales_trend(product_name)
            
            if df.empty:
                df = data_loader.get_total_sales_by_product()
                if df.empty:
                    return {"type": "text", "content": "未找到数据"}
                return {"type": "chart", "chart_type": "bar", "data": df, "title": "各商品总销量对比"}
            
            return {"type": "chart", "chart_type": "bar", "data": df, "title": f"{product_name}月度销量趋势"}
        
        elif tool_name == "plot_pie_chart":
            df = data_loader.get_total_sales_by_product()
            if df.empty:
                return {"type": "text", "content": "未找到销量数据"}
            
            return {"type": "chart", "chart_type": "pie", "data": df, "title": "商品销量占比"}
        
        elif tool_name == "generate_report":
            return self._generate_full_report(data_loader)
        
        return {"type": "text", "content": "暂无相关数据"}
    
    def _extract_product_name(self, question):
        """从问题中提取商品名称"""
        products = ['抽纸', '卷纸', '湿巾', '垃圾袋', '保鲜膜', '巧克力', '奇多', '运动饮料', '猴头菇']
        for product in products:
            if product in question:
                return product
        return None
    
    def _extract_username(self, question):
        """从问题中提取用户名"""
        usernames = ['王一珂', '张明远', '李雨桐', '田一颗']
        for username in usernames:
            if username in question:
                return username
        return None
    
    def _general_response(self, question, data_loader):
        """通用回答"""
        total_sales = data_loader.get_total_sales_by_product()
        if not total_sales.empty:
            top_product = total_sales.iloc[0]['product_name']
            top_sales = total_sales.iloc[0]['总销量']
        else:
            top_product = "暂无数据"
            top_sales = 0
        
        response = f"🤔 **分析您的问题:**\n\n您问的是：\"{question}\"\n\n"
        response += "📊 **数据概览:**\n"
        response += f"- 销量最高的商品: {top_product} ({top_sales}件)\n"
        response += f"- 商品总数: {len(data_loader.get_product_info()) if data_loader.products_df is not None else 0}\n"
        response += f"- 用户总数: {len(data_loader.get_user_info()) if data_loader.users_df is not None else 0}\n\n"
        response += "💡 **提示:** 您可以问我：\n"
        response += "- 哪个商品销量最高？\n"
        response += "- 抽纸的月度销量趋势\n"
        response += "- 绘制销量柱状图\n"
        response += "- 获取用户王一珂的信息"
        
        return {"type": "text", "content": response}
    
    def _generate_full_report(self, data_loader):
        """生成完整分析报告"""
        report = "# 📊 数据分析报告\n\n"
        
        report += "## 一、商品销量排名\n"
        df = data_loader.get_total_sales_by_product()
        if not df.empty:
            for idx, (_, row) in enumerate(df.head(5).iterrows(), 1):
                report += f"{idx}. **{row['product_name']}**: {row['总销量']} 件\n"
        else:
            report += "暂无数据\n"
        
        report += "\n## 二、月度销量趋势\n"
        df = data_loader.get_monthly_sales_trend()
        if not df.empty:
            report += "| 月份 | 销量 |\n|------|------|\n"
            for _, row in df.iterrows():
                report += f"| {row['月份']} | {row['销量']} |\n"
        else:
            report += "暂无数据\n"
        
        report += "\n## 三、用户概览\n"
        df = data_loader.get_user_info()
        if not df.empty:
            report += f"- 用户总数: {len(df)}\n"
            report += "- 最早注册: {df['register_date'].min().strftime('%Y-%m-%d')}\n"
            report += "- 最晚注册: {df['register_date'].max().strftime('%Y-%m-%d')}\n"
        else:
            report += "暂无数据\n"
        
        report += "\n## 四、活跃度统计\n"
        summary = data_loader.get_user_activity_summary()
        if summary:
            report += f"- 总活跃次数: {summary['总活跃次数']}\n"
            report += f"- 总活跃时长: {summary['总活跃时长(分钟)']} 分钟\n"
            report += f"- 平均活跃时长: {summary['平均活跃时长(分钟)']} 分钟\n"
        else:
            report += "暂无数据\n"
        
        return {"type": "report", "content": report, "chart_data": df}

# 绘制图表函数
def plot_chart(chart_type, data, title):
    """绘制图表"""
    plt.figure(figsize=(10, 6))
    
    if chart_type == "bar":
        if 'product_name' in data.columns:
            plt.bar(data['product_name'], data['总销量'], color='skyblue')
            plt.xticks(rotation=45)
            plt.ylabel('总销量')
        else:
            plt.bar(data['月份'], data['销量'], color='skyblue')
            plt.ylabel('销量')
    
    elif chart_type == "line":
        plt.plot(data['月份'], data['销量'], marker='o', color='orange', linewidth=2)
    
    elif chart_type == "pie":
        plt.pie(data['总销量'], labels=data['product_name'], autopct='%1.1f%%', startangle=90)
        plt.axis('equal')
    
    plt.title(title, fontsize=14)
    plt.xlabel('月份' if '月份' in data.columns else '商品', fontsize=12)
    plt.tight_layout()
    
    return plt

# Streamlit 主应用
def main():
    st.set_page_config(
        page_title="ChatBI 数据分析助手",
        page_icon="📊",
        layout="wide"
    )
    
    # 初始化会话状态
    if 'data_loader' not in st.session_state:
        st.session_state['data_loader'] = DataLoader()
    
    if 'chat_history' not in st.session_state:
        st.session_state['chat_history'] = []
    
    if 'analyzer' not in st.session_state:
        st.session_state['analyzer'] = MockAIAnalyzer()
    
    # 页面标题
    st.title("🤖 ChatBI 数据分析智能助手")
    st.subheader("基于 LangGraph + Streamlit 的数据分析平台")
    
    # 侧边栏
    with st.sidebar:
        st.markdown("## 📁 数据概览")
        
        if st.session_state['data_loaded']:
            dl = st.session_state['data_loader']
            
            if dl.products_df is not None:
                st.info(f"📦 商品数量: {len(dl.products_df)}")
            
            if dl.sales_df is not None:
                st.info(f"📈 销量记录: {len(dl.sales_df)} 条")
            
            if dl.users_df is not None:
                st.info(f"👥 用户数量: {len(dl.users_df)}")
            
            if dl.activity_df is not None:
                st.info(f"💬 活跃记录: {len(dl.activity_df)} 条")
            
            st.markdown("---")
            st.markdown("### 💡 常见问题")
            st.markdown("- 哪个商品销量最高？")
            st.markdown("- 抽纸的月度销量趋势")
            st.markdown("- 绘制销量柱状图")
            st.markdown("- 获取用户信息")
        
        else:
            st.error(f"❌ 数据加载失败: {st.session_state.get('load_error', '未知错误')}")
        
        if st.button("🔄 重新加载数据"):
            st.session_state['data_loader'] = DataLoader()
            st.rerun()
    
    # 聊天区域
    chat_container = st.container()
    
    # 显示聊天历史
    with chat_container:
        for message in st.session_state['chat_history']:
            with st.chat_message(message['role']):
                if message['type'] == 'text':
                    st.markdown(message.get('content', ''))
                elif message['type'] == 'chart':
                    if 'content' in message and message['content']:
                        st.markdown(message['content'])
                    if 'chart_type' in message and 'data' in message and 'title' in message:
                        fig = plot_chart(message['chart_type'], message['data'], message['title'])
                        st.pyplot(fig)
                elif message['type'] == 'report':
                    st.markdown(message.get('content', ''))
                    if 'chart_data' in message and message['chart_data'] is not None:
                        fig = plot_chart('bar', message['chart_data'], '月度销量趋势')
                        st.pyplot(fig)
    
    # 用户输入区域
    user_input = st.chat_input("请输入您的问题，例如：哪个商品销量最高？")
    
    if user_input:
        # 添加用户消息到历史
        st.session_state['chat_history'].append({
            'role': 'user',
            'type': 'text',
            'content': user_input
        })
        
        # AI分析
        with st.spinner("正在分析..."):
            result = st.session_state['analyzer'].analyze(
                user_input, 
                st.session_state['data_loader']
            )
            
            # 添加AI回复到历史
            st.session_state['chat_history'].append({
                'role': 'assistant',
                **result
            })
        
        # 刷新页面显示新消息
        st.rerun()

if __name__ == "__main__":
    main()