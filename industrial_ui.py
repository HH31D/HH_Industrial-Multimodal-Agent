import streamlit as st
import requests
import base64

# ================= 1. 页面高级 CSS 定制 =================
st.set_page_config(page_title="工业多模态排障", page_icon="🏭", layout="wide")

custom_css = """
<style>
    /* 侧边栏深色质感 */
    [data-testid="stSidebar"] {
        background-color: #1A1C24;
        color: white;
    }
    /* 侧边栏卡片 */
    .status-card {
        background: linear-gradient(135deg, #2C3E50, #000000);
        border-left: 4px solid #00FFCC;
        padding: 15px;
        border-radius: 8px;
        color: white;
        margin-bottom: 15px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.3);
    }
    /* 主界面渐变标题 */
    .title-text {
        background: -webkit-linear-gradient(45deg, #1E90FF, #00FFCC);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 900;
        font-size: 2.8rem;
    }
</style>
"""
st.markdown(custom_css, unsafe_allow_html=True)

# ================= 2. 侧边栏（系统状态控制台） =================
with st.sidebar:
    st.markdown('<h2 style="color: #00FFCC;">⚙️ 系统监控台</h2>', unsafe_allow_html=True)
    st.markdown("---")
    st.markdown('<div class="status-card"><b>👁️ 视觉节点</b><br>Qwen4-Max: <span style="color:#00FFCC">ONLINE</span></div>', unsafe_allow_html=True)
    st.markdown('<div class="status-card"><b>🧠 逻辑节点</b><br>DeepSeek: <span style="color:#00FFCC">ONLINE</span></div>', unsafe_allow_html=True)
    st.markdown('<div class="status-card"><b>🌐 联网节点</b><br>Tavily Search: <span style="color:#00FFCC">ONLINE</span></div>', unsafe_allow_html=True)
    st.markdown("---")
    st.info("💡 请在右侧聊天框直接上传/粘贴故障图片，并附上简单描述。")

# ================= 3. 主界面 =================
st.markdown('<h1 class="title-text">🏭 工业设备智能排障中心</h1>', unsafe_allow_html=True)
st.markdown("基于 **多模态视觉大模型 + Graph RAG 知识图谱 + 全网搜索兜底** 的端到端诊断闭环。")
st.divider()

# 状态管理
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "系统已就绪。请上传现场故障照片，并告诉我您遇到了什么问题。"}
    ]

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if "image" in msg and msg["image"]:
            st.image(msg["image"], width=400)

# ================= 4. 接收输入与请求后端 =================
if prompt_data := st.chat_input("描述故障或直接粘贴图片...", accept_file=True, file_type=["jpg", "jpeg", "png"]):
    
    user_text = prompt_data.text if prompt_data.text else "请分析这张设备故障图片并给出维修建议。"
    user_image = prompt_data.files[0] if prompt_data.files else None
    
    # 显示用户输入
    display_msg = {"role": "user", "content": user_text, "image": user_image}
    st.session_state.messages.append(display_msg)
    
    with st.chat_message("user"):
        st.markdown(user_text)
        if user_image:
            st.image(user_image, width=400)
            
    # 发送请求
    with st.chat_message("assistant"):
        with st.spinner("Agent 正在深度分析中，请稍候..."):
            url = "http://127.0.0.1:8001/analyze" 
            
            image_base64 = ""
            if user_image:
                image_bytes = user_image.getvalue()
                image_base64 = base64.b64encode(image_bytes).decode("utf-8")

            payload = {
                "question": user_text,
                "image_base64": image_base64,
                "session_id": "worker_01"
            }
            
            try:
                response = requests.post(url, data=payload, timeout=120)
                if response.status_code == 200:
                    answer = response.json().get("ai_answer", "未获取到回答")
                    st.markdown(answer)
                    st.session_state.messages.append({"role": "assistant", "content": answer})
                else:
                    st.error(f"系统异常，状态码: {response.status_code}")
            except Exception as e:
                st.error(f"无法连接到后端服务: {e}")