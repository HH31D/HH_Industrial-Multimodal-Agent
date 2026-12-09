import os
from fastapi import FastAPI, Form
from dotenv import load_dotenv
from neo4j import GraphDatabase
from tavily import TavilyClient  

# ---- LangChain 核心组件 ----
from langchain_openai import ChatOpenAI 
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage
from langchain.agents import create_agent

# 1. 环境配置
load_dotenv(dotenv_path="test1.env")
neo4j_password = os.getenv("NEO4J_PASSWORD")
deepseek_key = os.getenv("DEEPSEEK_API_KEY")
dashscope_key = os.getenv("DASHSCOPE_API_KEY")
tavily_key = os.getenv("TAVILY_API_KEY")

app = FastAPI(title="工业多模态排障系统")

# 2. 连接数据库
env_type = os.environ.get("RUN_ENV", "local")
db_host = "host.docker.internal" if env_type == "docker" else "127.0.0.1"
driver = GraphDatabase.driver(f"bolt://{db_host}:7687", auth=("neo4j", neo4j_password))

# 3. 定义模型
llm = ChatOpenAI(
    api_key=deepseek_key,
    model="deepseek-chat",
    base_url="https://api.deepseek.com",
    temperature=0
)

vl_llm = ChatOpenAI(
    api_key=dashscope_key,
    model="qwen4-max",
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1", 
    temperature=0
)

# 4. 定义工具
@tool
def analyze_image(image_base64: str) -> str:
    """当用户提供设备故障图片时，必须调用此工具提取图片中的物理故障特征。"""
    print(f"\n[后台日志] 正在调用视觉模型分析上传的图片...")
    try:
        base64_image_url = f"data:image/jpeg;base64,{image_base64}"
        message = HumanMessage(
            content=[
                {"type": "text", "text": "这是工业设备故障图。请专业且简短地描述图中的损坏特征，限15字以内。"},
                {"type": "image_url", "image_url": {"url": base64_image_url}},
            ]
        )
        response = vl_llm.invoke([message])
        print(f"[后台日志] 视觉模型识别结果: {response.content}")
        return response.content
    except Exception as e:
        return f"图片分析出错: {e}"

@tool
def query_industrial_graph(symptom: str) -> str:
    """根据故障文字特征，去工业知识图谱中查询维修方案。"""
    print(f"\n[后台日志] Agent 正在查图谱: {symptom}")
    prompt = f"你是图数据库专家。节点:Device, Module, Component。根据现象生成纯Cypher。现象：{symptom}。只返回代码。"
    ai_cypher = llm.invoke(prompt).content.strip().replace("```cypher", "").replace("```", "").strip()
    try:
        with driver.session(database="aieg") as session: 
            result = session.run(ai_cypher)
            data = [str(record) for record in result]
            return str(data) if data else "未查到相关故障记录。"
    except Exception as e:
        return f"查库报错: {e}"

@tool
def web_search(query: str) -> str:
    """当图谱查不到相关内容，或需要最新全网知识时，调用此工具联网搜索。"""
    print(f"\n[后台日志] 正在联网搜索: {query}")
    try:
        tavily_client = TavilyClient(api_key=tavily_key)
        response = tavily_client.search(query=query, max_results=3)
        results = [f"【{r['title']}】: {r['content']}" for r in response['results']]
        return "\n".join(results)
    except Exception as e:
        return f"联网搜索失败: {e}"

tools = [analyze_image, query_industrial_graph, web_search]

# 5. 组装 Agent
agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt="你是资深工业排障专家。请根据用户提供的故障特征，查询图谱并给出维修建议。"
)

# 6. FastAPI 接口
@app.post("/analyze")
async def analyze(
    question: str = Form(""),  
    image_base64: str = Form(""),  
    session_id: str = Form(...)
):
    # 🚀 如果前端传了图片，我们直接在后端强制调用视觉工具，绝对不依赖大模型的“自主判断”
    if image_base64:
        print("\n[后台日志] 检测到图片上传，强制执行视觉分析...")
        image_features = analyze_image.invoke({"image_base64": image_base64})
        # 将视觉识别的结果拼接到问题里
        input_text = f"用户上传了图片，视觉识别出的故障特征是：{image_features}。用户描述：{question}"
    else:
        input_text = question
        
    try:
        result = agent.invoke(
            {"messages": [{"role": "user", "content": input_text}]},
            config={"configurable": {"thread_id": session_id}} 
        )
        final_answer = result["messages"][-1].content
        return {"ai_answer": final_answer}
    except Exception as e:
        return {"ai_answer": f"系统报错: {e}"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)