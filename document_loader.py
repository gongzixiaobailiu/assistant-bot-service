from langchain_community.document_loaders import TextLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
import os


class DocumentLoader:
    def __init__(self, chunk_size=200, chunk_overlap=20):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", "。", "！", "？", "；", "，", " ", ""]
        )

    def load_documents(self, directory_path):
        """加载目录下的所有文档"""
        all_documents = []

        for filename in os.listdir(directory_path):
            file_path = os.path.join(directory_path, filename)

            try:
                if filename.endswith('.txt'):
                    loader = TextLoader(file_path, encoding='utf-8')
                elif filename.endswith('.pdf'):
                    loader = PyPDFLoader(file_path)
                else:
                    continue

                documents = loader.load()
                # 添加文档来源元数据
                for doc in documents:
                    doc.metadata['source'] = filename

                # 文本分块
                chunks = self.text_splitter.split_documents(documents)
                all_documents.extend(chunks)
                print(f"✅ 已加载 {filename}: {len(chunks)} 个片段")

            except Exception as e:
                print(f"❌ 加载 {filename} 失败: {e}")

        return all_documents