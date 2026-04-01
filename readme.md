# 项目简介
## 项目名称：基于RAG的企业知识库智能客服系统

技术栈：Python 3.10 + LangChain + ChromaDB + OpenAI API + Streamlit

## 项目描述：
开发了一个企业级智能客服系统，能够基于公司内部文档（FAQ、产品手册、政策文件）自动回答用户问题。
系统采用RAG架构，有效解决了大模型的幻觉问题，回答准确率达到85%以上。
项目包含完整的文档处理、向量检索、对话管理模块，并提供了Web交互界面。

## 核心亮点：

实现了PDF/Word/TXT多种格式文档的自动加载与智能分块

采用ChromaDB向量数据库，支持混合检索（向量+关键词）

设计了缓存机制，相同问题重复查询时响应时间<500ms

提供了评估测试集，可量化回答准确率和召回率

```markdown
customer_service_bot/
├── app.py                 # Streamlit主程序
├── rag_engine.py          # RAG核心引擎
├── document_loader.py     # 文档加载器
├── config.py              # 配置文件
├── .env                   # API密钥
├── requirements.txt       # 依赖列表
└── knowledge_base/        # 知识库文件夹
    ├── faq.txt
    └── product_manual.pdf
```

