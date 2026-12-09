<img width="1887" height="892" alt="2cf6dfefdf86c644fa6c1d5396f99a49" src="https://github.com/user-attachments/assets/6ed71b99-980b-4299-b589-c95aaf4c7c56" />
<img width="1803" height="900" alt="46132cc41bf6070049eaeee3954cdbaa" src="https://github.com/user-attachments/assets/43fe0ffc-3f62-4001-9f4e-ef345747fb30" />
# 🏭 工业设备多模态排障 Agent (基于 LangChain + 视觉大模型)
## 📖 项目简介
本项目针对工业设备故障排查高度依赖老专家经验，且需结合现场图片判断的痛点，基于 **LangChain** 框架开发了一套支持“图文输入”的多模态智能排障系统。

## ✨ 核心亮点
- **多模态工具编排**：将视觉大模型（提取图像故障特征）与 Neo4j 图谱查询封装为独立 `@tool`。
- **自主决策调度**：利用 LangChain 的新版 `create_agent`，让大模型自主调度多工具协同排障。
- **复杂图谱设计**：针对设备、模块、元器件设计多层级 **BOM 因果图谱**，实现从“设备异常现象”到“底层故障元器件”的多跳推演。
- **联网兜底机制**：集成 Tavily 搜索引擎，当本地图谱查不到时，自动触发联网搜索最新方案。

## 🛠️ 技术栈
Python / LangChain / Neo4j / 多模态大模型 (Qwen4-Max) / Tavily Search / Streamlit / FastAPI / Docker

## 🖼️ 效果展示
*(这里放你刚才拖拽的网页截图)*

## 🚀 快速启动
1. 安装依赖：`pip install -r requirements.txt`
2. 配置环境变量（新建 `.env` 文件）：
   ```text
   NEO4J_PASSWORD=你的数据库密码
   DEEPSEEK_API_KEY=你的逻辑大模型密钥
   DASHSCOPE_API_KEY=你的阿里视觉模型密钥
   TAVILY_API_KEY=你的联网搜索密钥
