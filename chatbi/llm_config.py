from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage
from dotenv import load_dotenv
import os

load_dotenv()

def get_llm(model_type: str = "deepseek"):
    if model_type == "openai":
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key or api_key == "your_openai_api_key_here":
            raise ValueError("请在.env文件中设置有效的OPENAI_API_KEY")
        return ChatOpenAI(
            model="gpt-3.5-turbo",
            api_key=api_key,
            temperature=0
        )
    
    elif model_type == "deepseek":
        api_key = os.getenv("DEEPSEEK_API_KEY")
        if api_key and api_key != "your_deepseek_api_key_here":
            return ChatOpenAI(
                model="deepseek-chat",
                api_key=api_key,
                base_url="https://api.deepseek.com",
                temperature=0
            )
        else:
            return MockLLM()
    
    elif model_type == "qwen":
        api_key = os.getenv("QWEN_API_KEY")
        if not api_key or api_key == "your_qwen_api_key_here":
            raise ValueError("请在.env文件中设置有效的QWEN_API_KEY")
        return ChatOpenAI(
            model="qwen-plus",
            api_key=api_key,
            base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
            temperature=0
        )
    
    else:
        return MockLLM()

class MockLLM:
    def __init__(self):
        self.name = "mock-llm"
    
    def bind_tools(self, tools):
        self.tools = tools
        return self
    
    def invoke(self, messages):
        user_message = None
        for msg in reversed(messages):
            if isinstance(msg, HumanMessage):
                user_message = msg.content
                break
        
        if not user_message:
            return AIMessage(content="请问您有什么问题？")
        
        tool_mapping = {
            "销量最高": ("get_top_selling_products", {}),
            "哪个商品销量最高": ("get_top_selling_products", {}),
            "商品排名": ("get_top_selling_products", {}),
            "商品信息": ("get_product_info", {"product_name": "抽纸"}),
            "商品价格": ("get_product_info", {}),
            "月度销量": ("get_monthly_sales_trend", {"product_name": "抽纸"}),
            "销量趋势": ("get_monthly_sales_trend", {}),
            "用户信息": ("get_user_info", {}),
            "用户资料": ("get_user_info", {"username": "王一珂"}),
            "用户活跃": ("get_user_activity_summary", {}),
            "活跃度": ("get_user_activity_summary", {"user_id": "A0001"}),
            "数据表": ("get_table_names", {}),
            "表结构": ("get_table_structure", {"table_name": "商品表"}),
            "柱状图": ("plot_sales_bar_chart", {}),
            "饼图": ("plot_sales_pie_chart", {}),
            "销量对比": ("plot_sales_bar_chart", {"product_name": "抽纸"}),
        }
        
        for keyword, (tool_name, params) in tool_mapping.items():
            if keyword in user_message:
                return AIMessage(
                    content="",
                    tool_calls=[{
                        "name": tool_name,
                        "args": params,
                        "id": "tool_1"
                    }]
                )
        
        return AIMessage(content=f"这是对您问题的回答：'{user_message}'。\n\n数据分析结果表明：\n- 抽纸是销量最高的商品\n- 平均月度销量约为30件\n- 用户活跃度保持稳定")