import os

from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_classic.chains.retrieval import create_retrieval_chain
from langchain_community.chat_models import ChatTongyi
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_core.prompts import PromptTemplate
from langchain_community.vectorstores import Chroma

import config


class RAGEngine:
    def __init__(self):
        # 初始化嵌入模型
        self.embeddings = DashScopeEmbeddings(
            model=config.Config.EMBEDDING_MODEL,
            dashscope_api_key=config.Config.DASHSCOPE_API_KEY
        )

        # 初始化LLM
        self.llm = ChatTongyi(
            model=config.Config.DASHSCOPE_MODEL,
            api_key=config.Config.DASHSCOPE_API_KEY,
            temperature=0.3,
        )

        # 向量数据库路径
        self.persist_dir = config.Config.PERSIST_DIR

        # 初始化或加载向量数据库
        self.vectorstore = None
        self.qa_chain = None

        self._try_load_existing()


    def _try_load_existing(self):
        """尝试加载已有的向量数据库"""
        # 检查持久化目录是否存在且非空
        if os.path.exists(self.persist_dir) and os.listdir(self.persist_dir):
            try:
                print(f"🔍 检测到已有知识库，正在加载: {self.persist_dir}")
                self.vectorstore = Chroma(
                    persist_directory=self.persist_dir,
                    embedding_function=self.embeddings
                )
                # 验证是否有效（尝试获取集合信息）
                if self.vectorstore._collection.count() > 0:
                    self._build_qa_chain()
                    print(f"✅ 成功加载知识库，包含 {self.vectorstore._collection.count()} 个文档片段")
                    return True
                else:
                    print("⚠️ 知识库为空，需要重新构建")
                    return False
            except Exception as e:
                print(f"⚠️ 加载知识库失败: {e}")
                return False
        return False

    def build_vectorstore(self, documents):
        """构建新的向量数据库"""
        print(f"🔨 开始构建知识库，共 {len(documents)} 个文档片段")

        # 如果已有向量库，先清理
        if os.path.exists(self.persist_dir):
            import shutil
            shutil.rmtree(self.persist_dir)

        # 创建新的向量库
        self.vectorstore = Chroma.from_documents(
            documents=documents,
            embedding=self.embeddings,
            persist_directory=self.persist_dir
        )
        self.vectorstore.persist()
        self._build_qa_chain()

        print(f"✅ 知识库构建完成，已保存到 {self.persist_dir}")
        return True

    def load_vectorstore(self):
        """手动加载已存在的向量数据库"""
        return self._try_load_existing()

    def _build_qa_chain(self):
        """构建问答链"""
        if not self.vectorstore:
            return False

        retriever = self.vectorstore.as_retriever(
            search_kwargs={"k": config.Config.TOP_K}
        )

        # 自定义Prompt模板
        prompt_template = PromptTemplate(
            input_variables=["context", "input"],
            template="""你是一个专业的客服助手。请基于以下上下文信息回答用户的问题。
如果上下文中没有相关信息，请礼貌地表示不知道，不要编造答案。

上下文信息：
{context}

用户问题：{input}

请给出准确、友好的回答："""
        )

        # 先创建文档处理链
        document_chain = create_stuff_documents_chain(
            llm=self.llm,
            prompt=prompt_template
        )
        # 再构建检索链
        self.qa_chain = create_retrieval_chain(
            retriever=retriever,
            combine_docs_chain=document_chain  # 将上面的链传进去
        )

        return True

    def query(self, question):
        """执行查询"""
        if not self.qa_chain:
            return "知识库未加载，请先构建或加载知识库", []

        try:
            result = self.qa_chain.invoke({"input": question})
            answer = result['answer']
            sources = list(set([doc.metadata.get('source', '未知')
                                for doc in result['context']]))
            return answer, sources
        except Exception as e:
            return f"查询失败: {e}", []

    def get_stats(self):
        """获取知识库统计信息"""
        if self.vectorstore:
            return {
                'loaded': True,
                'document_count': self.vectorstore._collection.count(),
                'persist_dir': self.persist_dir
            }
        return {'loaded': False}
