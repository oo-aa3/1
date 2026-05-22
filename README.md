# 🤖 ChatBI 数据分析智能助手

基于 LangGraph + Streamlit 的对话式数据分析平台，支持自然语言提问、自动数据处理和可视化图表生成。

## ✨ 功能特性

- 📊 **自然语言查询** - 支持中文自然语言提问
- 📈 **数据可视化** - 自动生成柱状图、折线图、饼图
- 🔄 **多轮对话** - 支持上下文对话历史
- 📁 **Excel 数据** - 自动读取 Excel 数据文件

## 🚀 快速开始

### 环境要求

- Python 3.8+
- Streamlit
- Pandas
- Matplotlib

### 安装依赖

```bash
pip install -r requirements.txt
```

### 运行应用

```bash
cd chatbi
streamlit run app.py
```

### 访问地址

- 本地访问: http://localhost:8501

## 📁 项目结构

```
├── chatbi/                    # Streamlit 网页应用
│   ├── app.py                 # 主应用入口
│   └── start_app.ps1         # Windows 启动脚本
├── langGraph_agent/           # LangGraph 原始代码
├── project_data/              # 数据文件
├── requirements.txt           # 依赖列表
└── README.md                  # 项目说明
```

## 💡 使用示例

| 问题 | 功能 |
|------|------|
| "哪个商品销量最高？" | 获取销量排名 |
| "抽纸的月度销量趋势" | 查看销量趋势 |
| "绘制销量柱状图" | 生成柱状图 |
| "生成分析报告" | 生成完整报告 |

## 📊 支持的数据表

- **商品表** - 商品信息和价格
- **销量表** - 月度销量数据
- **用户表** - 用户信息
- **用户活跃表** - 用户活跃记录

## 🛠️ 技术栈

- **前端**: Streamlit
- **工作流**: LangGraph
- **数据分析**: Pandas
- **可视化**: Matplotlib

## 📝 License

MIT License
