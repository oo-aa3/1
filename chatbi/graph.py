from typing import TypedDict, Annotated, Literal
from langchain_core.messages import AnyMessage, SystemMessage, HumanMessage, AIMessage, ToolMessage
from langgraph.graph import StateGraph, add_messages
from langgraph.constants import START, END
from langgraph.prebuilt import ToolNode
from langchain_core.tools import StructuredTool
import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from tools import *

class BIState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]

def create_langchain_tools():
    tools = []
    
    tools.append(StructuredTool.from_function(get_product_info))
    tools.append(StructuredTool.from_function(get_top_selling_products))
    tools.append(StructuredTool.from_function(get_monthly_sales_trend))
    tools.append(StructuredTool.from_function(get_user_info))
    tools.append(StructuredTool.from_function(get_user_activity_summary))
    tools.append(StructuredTool.from_function(get_table_names))
    tools.append(StructuredTool.from_function(get_table_structure))
    tools.append(StructuredTool.from_function(plot_sales_bar_chart))
    tools.append(StructuredTool.from_function(plot_sales_pie_chart))
    tools.append(StructuredTool.from_function(run_python_script))
    
    return tools

def should_continue(state: BIState) -> Literal["tool_node", "end"]:
    messages = state["messages"]
    last_message = messages[-1]
    
    if isinstance(last_message, AIMessage) and last_message.tool_calls:
        return "tool_node"
    return "end"

def call_agent(state: BIState, llm):
    system_prompt = """
你是一个数据分析智能助手，擅长分析和回答与商品、销量、用户相关的问题。

可用工具列表:
1. get_product_info - 获取商品信息
2. get_top_selling_products - 获取销量最高的商品排名
3. get_monthly_sales_trend - 获取月度销量趋势数据
4. get_user_info - 获取用户信息
5. get_user_activity_summary - 获取用户活跃度统计
6. get_table_names - 获取所有数据表名称
7. get_table_structure - 获取数据表结构信息
8. plot_sales_bar_chart - 绘制销量柱状图
9. plot_sales_pie_chart - 绘制销量占比饼图
10. run_python_script - 执行Python代码

请根据用户的问题选择合适的工具进行调用。

如果你已经收到了工具执行结果，请直接总结回答用户的问题，不需要再调用工具。

回答时请使用自然、友好的语言。
"""
    
    messages = [SystemMessage(content=system_prompt)] + state["messages"]
    
    tools = create_langchain_tools()
    llm_with_tools = llm.bind_tools(tools)
    
    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}

def build_graph(llm):
    workflow = StateGraph(BIState)
    
    workflow.add_node("agent", lambda state: call_agent(state, llm))
    
    tools = create_langchain_tools()
    tool_node = ToolNode(tools)
    workflow.add_node("tool_node", tool_node)
    
    workflow.add_edge(START, "agent")
    
    workflow.add_conditional_edges(
        "agent",
        should_continue,
        {
            "tool_node": "tool_node",
            END: END
        }
    )
    
    workflow.add_edge("tool_node", "agent")
    
    graph = workflow.compile()
    return graph