import streamlit as st
from rag_engine import RAGEngine
from document_loader import DocumentLoader
import config
import os

# 页面配置
st.set_page_config(
    page_title="智能客服助手",
    page_icon="🤖",
    layout="wide"
)

# 初始化session state
if 'rag_engine' not in st.session_state:
    st.session_state.rag_engine = RAGEngine()
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'kb_loaded' not in st.session_state:
    # 检查是否已有加载的知识库
    stats = st.session_state.rag_engine.get_stats()
    st.session_state.kb_loaded = stats['loaded']

# ==================== 侧边栏 ====================
with st.sidebar:
    st.title("📚 知识库管理")

    # 显示当前状态
    stats = st.session_state.rag_engine.get_stats()
    if stats['loaded']:
        st.success(f"✅ 知识库已加载")
        st.info(f"📊 文档片段数: {stats['document_count']}")
        st.caption(f"💾 存储位置: {stats['persist_dir']}")

        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔄 重新加载"):
                if st.session_state.rag_engine.load_vectorstore():
                    st.success("知识库重新加载成功")
                    st.rerun()
                else:
                    st.error("加载失败，请重新构建")
        with col2:
            if st.button("🗑️ 清空对话"):
                st.session_state.messages = []
                st.rerun()
    else:
        st.warning("⚠️ 知识库未加载")

    st.divider()

    # 配置信息
    st.subheader("⚙️ 配置信息")
    st.info(f"""
    - 分块大小: {config.Config.CHUNK_SIZE}
    - 检索数量: {config.Config.TOP_K}
    - 模型: {config.Config.DASHSCOPE_MODEL}
    """)

    # 知识库构建区域（仅当未加载时显示）
    if not st.session_state.kb_loaded:
        st.subheader("🔨 构建知识库")

        # 文档上传区域
        uploaded_files = st.file_uploader(
            "上传文档（支持TXT、PDF）",
            type=['txt', 'pdf'],
            accept_multiple_files=True
        )

        # 保存上传的文件
        temp_kb_path = "temp_kb"
        if uploaded_files:
            os.makedirs(temp_kb_path, exist_ok=True)
            for file in uploaded_files:
                file_path = os.path.join(temp_kb_path, file.name)
                with open(file_path, "wb") as f:
                    f.write(file.getbuffer())
            st.success(f"已上传 {len(uploaded_files)} 个文件")

        # 构建知识库按钮
        kb_source = st.radio(
            "知识库来源",
            ["上传的文件", "默认 knowledge_base 文件夹"]
        )

        if st.button("🚀 构建知识库", type="primary"):
            with st.spinner("正在处理文档..."):
                loader = DocumentLoader(
                    chunk_size=config.Config.CHUNK_SIZE,
                    chunk_overlap=config.Config.CHUNK_OVERLAP
                )

                # 选择文档来源
                if kb_source == "上传的文件" and os.path.exists(temp_kb_path):
                    kb_path = temp_kb_path
                else:
                    kb_path = "knowledge_base"

                if not os.path.exists(kb_path):
                    st.error(f"❌ 找不到知识库路径: {kb_path}")
                else:
                    documents = loader.load_documents(kb_path)

                    if documents:
                        # 构建向量库
                        if st.session_state.rag_engine.build_vectorstore(documents):
                            st.session_state.kb_loaded = True
                            st.success(f"✅ 知识库构建成功！共 {len(documents)} 个文档片段")
                            st.rerun()
                        else:
                            st.error("❌ 知识库构建失败")
                    else:
                        st.error("❌ 未找到有效文档")

# ==================== 主界面 - 聊天区域 ====================
st.title("🤖 智能客服助手")
st.caption("基于RAG技术的企业知识库问答系统（支持知识库持久化）")

# 显示知识库状态提示
if not st.session_state.kb_loaded:
    st.info("💡 请先在左侧构建或加载知识库，然后开始提问")
else:
    # 显示聊天历史
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if "sources" in message and message["sources"]:
                st.caption(f"📖 参考来源: {', '.join(message['sources'])}")

    # 用户输入
    if prompt := st.chat_input("请输入您的问题..."):
        # 显示用户消息
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # 生成回复
        with st.chat_message("assistant"):
            with st.spinner("🔍 正在检索知识库..."):
                answer, sources = st.session_state.rag_engine.query(prompt)
                st.markdown(answer)
                if sources:
                    st.caption(f"📖 参考来源: {', '.join(sources)}")

        # 保存助手回复
        st.session_state.messages.append({
            "role": "assistant",
            "content": answer,
            "sources": sources
        })