import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # API配置
    DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY")
    DASHSCOPE_MODEL = "qwen3-max"
    EMBEDDING_MODEL = "text-embedding-v2"

    # RAG配置
    CHUNK_SIZE = 200  # 文本分块大小
    CHUNK_OVERLAP = 20  # 分块重叠大小
    TOP_K = 3  # 检索返回的最相关文档数

    # 向量数据库配置
    PERSIST_DIR = "./chroma_db"  # 持久化目录