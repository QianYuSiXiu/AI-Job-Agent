"""
【文件作用】：ChromaDB 向量数据库的存储与语义检索 (Embedding & Vector Query)
【核心技术】：ChromaDB + 硅基流动 BAAI/bge-large-zh-v1.5 中文向量 API
"""

import os
import httpx
import chromadb
from chromadb import EmbeddingFunction, Documents, Embeddings
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


# ==========================================
# 1. 自定义硅基流动中文向量提取器 (Embedding Function)
# ==========================================
class SiliconFlowEmbeddingFunction(EmbeddingFunction):
    def __init__(self):
        self.api_key = os.getenv("LLM_API_KEY")
        self.base_url = os.getenv("LLM_BASE_URL", "https://api.siliconflow.cn/v1")
        self.model = "BAAI/bge-large-zh-v1.5"

        if not self.api_key or "sk-" not in self.api_key:
            raise ValueError("错误：未检测到有效的 LLM_API_KEY，请检查 .env 文件！")

        http_client = httpx.Client(trust_env=False)
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url,
            http_client=http_client
        )

    # 👈 补充新增 name() 方法，明确告知 ChromaDB 自定义向量器的名字
    def name(self) -> str:
        return "siliconflow_bge_large_zh"

    def __call__(self, input: Documents) -> Embeddings:
        """批量计算传入文本切片的高维语义向量"""
        response = self.client.embeddings.create(
            model=self.model,
            input=input
        )
        return [data.embedding for data in response.data]


# ==========================================
# 2. 初始化数据库与集合
# ==========================================
custom_ef = SiliconFlowEmbeddingFunction()

# 创建本地持久化向量数据库
chroma_client = chromadb.PersistentClient(path="./chroma_db")

# 创建或获取集合
collection = chroma_client.get_or_create_collection(
    name="resume_collection",
    embedding_function=custom_ef
)


def add_resume_chunks(user_id: str, chunks: list[str]):
    """将切分好的简历文本块计算向量，并存入 ChromaDB 向量数据库"""
    if not chunks:
        print("[⚠️ 警告] 传入的文本切片为空，取消入库")
        return

    ids = [f"user_{user_id}_{i}" for i in range(len(chunks))]
    metadatas = [{"user_id": user_id} for _ in chunks]

    collection.add(
        documents=chunks,
        metadatas=metadatas,
        ids=ids
    )
    print(f"[📂 向量库] 成功调用在线 BAAI 向量 API，为用户 {user_id} 存入 {len(chunks)} 条文本切片！")


def search_resume_context(user_id: str, query: str, top_k: int = 3) -> str:
    """根据用户提问，计算余弦相似度召回最相关的 Top-K 条简历切片"""
    results = collection.query(
        query_texts=[query],
        n_results=top_k,
        where={"user_id": user_id}
    )

    documents = results['documents'][0] if results['documents'] else []
    context = "\n---\n".join(documents)
    print("查询用户ID:", user_id)
    print("查询内容:", query)
    return context