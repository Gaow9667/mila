import streamlit as st
from openai import OpenAI
import os

# 页面配置
st.set_page_config(
    page_title="AI 心理咨询师",
    page_icon="🧠",
    layout="centered"
)

# 侧边栏配置
with st.sidebar:
    st.header("⚙️ 设置")
    
    try:
        default_key = st.secrets.get("DEEPSEEK_API_KEY")
    except:
        default_key = os.getenv("DEEPSEEK_API_KEY", "")

    if default_key:
        st.success("✅ 已激活授权许可")
        api_key = default_key
    else:
        api_key = st.text_input("请输入 API Key", type="password", help="推荐使用 DeepSeek 或兼容 OpenAI 格式的 Key")
    
    base_url = st.text_input("Base URL", value="https://api.deepseek.com", help="例如: https://api.deepseek.com")
    model_name = st.text_input("模型名称", value="deepseek-chat", help="例如: deepseek-chat")
    
    st.markdown("---")
    st.markdown("### 关于")
    st.markdown("我是您的专属 AI 心理咨询师，拥有20年从业经验。")
    st.markdown("无论您遇到什么感情困扰，都可以向我倾诉。")
    
    if st.button("🗑️ 清空对话记录"):
        st.session_state.messages = []
        st.rerun()

# 主标题
st.title("🧠 资深心理咨询师")
st.markdown("你好，我是从业20年的心理咨询师。请告诉我你的困扰，我会用心倾听并为你解答。")

# 初始化聊天记录
if "messages" not in st.session_state:
    st.session_state.messages = []

# 显示聊天记录
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 处理用户输入
if prompt := st.chat_input("请输入你的问题..."):
    if not api_key:
        st.error("请先在左侧设置 API Key")
        st.stop()

    # 显示用户消息
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 生成回复
    client = OpenAI(api_key=api_key, base_url=base_url)
    
    # 构建完整的消息列表，包含系统提示词
    system_prompt = """
    你是一位从业20年的心理咨询师。
    用户有一些感情问题需要你帮解答。
    请以对话的形式和用户交互。
    你的态度应该是专业、共情、耐心且具有引导性的。
    请始终使用简体中文回答。
    """
    
    messages = [{"role": "system", "content": system_prompt}] + [
        {"role": m["role"], "content": m["content"]} 
        for m in st.session_state.messages
    ]

    with st.chat_message("assistant"):
        stream = client.chat.completions.create(
            model=model_name,
            messages=messages,
            stream=True
        )
        response = st.write_stream(stream)
    
    st.session_state.messages.append({"role": "assistant", "content": response})
