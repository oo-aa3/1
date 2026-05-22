import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from langchain_core.messages import HumanMessage, AIMessage
from graph import build_graph
from llm_config import get_llm

def run_chatbot():
    print("欢迎使用 ChatBI 数据分析智能助手！")
    print("您可以问我关于商品、销量、用户的问题，例如：")
    print("- 哪个商品销量最高？")
    print("- 抽纸的月度销量趋势是怎样的？")
    print("- 绘制销量柱状图")
    print("输入 'q' 或 'exit' 退出对话\n")
    
    llm = get_llm("deepseek")
    graph = build_graph(llm)
    
    messages = []
    
    while True:
        user_input = input("您: ")
        if user_input.lower() in ['q', 'exit', 'quit']:
            print("再见！感谢使用 ChatBI 数据分析智能助手。")
            break
        
        messages.append(HumanMessage(content=user_input))
        
        try:
            result = graph.invoke({"messages": messages})
            
            last_message = result["messages"][-1]
            if isinstance(last_message, AIMessage):
                print(f"助手: {last_message.content}")
                messages.append(last_message)
            else:
                print(f"助手: {last_message}")
                
        except Exception as e:
            print(f"发生错误: {str(e)}")

def run_batch_tests():
    test_cases = [
        "哪个商品销量最高？",
        "获取所有商品信息",
        "绘制销量柱状图",
        "绘制销量饼图",
        "获取用户王一珂的信息",
        "获取用户活跃度统计"
    ]
    
    print("=== 批量测试模式 ===\n")
    
    llm = get_llm("deepseek")
    graph = build_graph(llm)
    
    for i, question in enumerate(test_cases, 1):
        print(f"测试 {i}: {question}")
        messages = [HumanMessage(content=question)]
        
        try:
            result = graph.invoke({"messages": messages})
            last_message = result["messages"][-1]
            if isinstance(last_message, AIMessage):
                print(f"答: {last_message.content}\n")
            else:
                print(f"答: {last_message}\n")
        except Exception as e:
            print(f"错误: {str(e)}\n")

def generate_report():
    print("=== 生成数据分析报告 ===\n")
    
    from tools import (
        get_top_selling_products,
        get_monthly_sales_trend,
        get_user_info,
        get_user_activity_summary,
        plot_sales_bar_chart,
        plot_sales_pie_chart
    )
    
    report = "# 数据分析报告\n\n"
    report += "## 一、商品销量排名\n"
    report += get_top_selling_products(10) + "\n\n"
    
    report += "## 二、月度销量趋势\n"
    report += get_monthly_sales_trend() + "\n\n"
    
    report += "## 三、用户信息概览\n"
    report += get_user_info() + "\n\n"
    
    report += "## 四、用户活跃度统计\n"
    report += get_user_activity_summary() + "\n\n"
    
    report += "## 五、图表生成\n"
    bar_chart = plot_sales_bar_chart()
    pie_chart = plot_sales_pie_chart()
    report += f"- 销量柱状图: {bar_chart}\n"
    report += f"- 销量饼图: {pie_chart}\n"
    
    report_path = os.path.join(os.path.dirname(__file__), 'output', 'analysis_report.txt')
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(report)
    print(f"\n报告已保存到: {report_path}")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        if sys.argv[1] == "test":
            run_batch_tests()
        elif sys.argv[1] == "report":
            generate_report()
        else:
            print("用法: python main.py [test|report]")
            print("不带参数运行则进入交互式聊天模式")
    else:
        run_chatbot()