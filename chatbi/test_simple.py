import sys
sys.path.append('.')

from tools import (
    get_top_selling_products,
    get_product_info,
    get_monthly_sales_trend,
    get_user_info,
    get_user_activity_summary,
    get_table_names,
    get_table_structure,
    plot_sales_bar_chart,
    plot_sales_pie_chart
)

print("=== 测试工具函数 ===\n")

print("1. 测试 get_top_selling_products:")
print(get_top_selling_products(5))

print("\n2. 测试 get_product_info:")
print(get_product_info("抽纸"))

print("\n3. 测试 get_monthly_sales_trend:")
print(get_monthly_sales_trend("抽纸"))

print("\n4. 测试 get_user_info:")
print(get_user_info("王一珂"))

print("\n5. 测试 get_user_activity_summary:")
print(get_user_activity_summary("A0001"))

print("\n6. 测试 get_table_names:")
print(get_table_names())

print("\n7. 测试 get_table_structure:")
print(get_table_structure("商品表"))

print("\n8. 测试 plot_sales_bar_chart:")
print(plot_sales_bar_chart())

print("\n9. 测试 plot_sales_pie_chart:")
print(plot_sales_pie_chart())

print("\n=== 所有测试完成 ===")