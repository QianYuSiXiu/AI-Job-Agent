from importlib.resources import contents

from fastapi import FastAPI,UploadFile, File , Form

from app.core.llm import llm_client
from app.rag.parser import parse_pdf_and_split
from app.rag.vector_store import add_resume_chunks, search_resume_context
# 从 app 模块中引入定义好的数据契约类与业务处理函数
from app.schemas import (
    JobAnalyzeRequest, JobAnalyzeResponse,
    RagQueryRequest, RagQueryRequest, RagQueryResponse
)
from app.services.analyzer import analyze_job_match

"""
【文件作用】：FastAPI 应用的主入口文件（相当于 Spring Boot 的 BackendApplication + Controller）
【核心技术】：FastAPI 路由管理、Uvicorn Web 容器启动
"""
# 1. 实例化 FastAPI 主应用对象（相当于 Spring Boot 的容器上下文）
app = FastAPI(title="AI Job Agent Engine")

# 2. 健康检查接口 (GET 请求)
@app.get("/health")
def health_check():
    return {"status": "ok", "service": "agent-engine"}

@app.post("/agent/analyze", response_model=JobAnalyzeResponse)
def analyze_job(payload: JobAnalyzeRequest):
    # 阶段1：调用大模型分析
    """
       【作用】：供外部检测当前 Python AI 服务是否存活
       【类比】：相当于 Spring Boot 中的 @GetMapping("/health")
    """
    return analyze_job_match(payload)

# 新增RAG接口1：上传PDF简历并向量化入库
# 告诉 FastAPI：“生成一个 POST 类型的接口卡片”
@app.post("/rag/upload-resume")
async def upload_resume(
        user_id: str = Form(...),     # 告诉 FastAPI：“生成一个单行文本输入框”
        file: UploadFile = File(...)  # 告诉 FastAPI：“生成一个文件上传按钮”
):
    # 1. 读取上传文件的二进制字节流
    contents = await file.read()

    # 2. 调用解析器解析 PDF 文件内容
    chunks = parse_pdf_and_split(contents)

    # 3. 将解析结果存入chromaDB向量库
    add_resume_chunks(user_id, chunks)
    return {
        "status": "success",
        "message": f"简历解析成功，已生成{len(chunks)}个向量切片"
    }

# 新增RAG接口2：基于向量检索的简历精准回答
@app.post("/rag/query",response_model = RagQueryResponse)
def queru_resume_rag(payload: RagQueryRequest):
    # 1. 先去ChromaDB向量库检索与问题最相关的 3 条简历切片
    context = search_resume_context(payload.user_id, payload.question, top_k=3)

    # 2. 构造带上下文的开卷考 System prompt
    system_prompt = (
        "你是一位智能求职助手。请严格根据下面给出的候选人【简历参考片段】回答问题。\n"
        "如果简历片段中没有提及相关信息，请诚实回答“简历中未提及该信息”，绝不能凭空捏造。\n\n"
        f"【简历参考片段】:\n{context}"
    )

    # 3. 发送给大模型进行总结
    ai_dict = llm_client.chat_structured(system_prompt, payload.question)
    # 如果大模型返回的字典里有answer字段，用它，否则尝试全文本兜底
    answer_text = ai_dict.get("answer") or str(ai_dict)

    return RagQueryResponse(
        answer=answer_text,
        retrieved_context=context
    )



# def analyze_mock(payload: JobAnalyzeRequest):
#     # 阶段0：Mock 数据连通性验证
#     return JobAnalyzeResponse(
#         match_score=85,
#         suggestions=[
#             "【Mock数据】增加 Redis 缓存穿透解决经验",
#             "【Mock数据】补充 Kafka 消息积压处理案例"
#         ]
#     )

# 本地启动服务器配置
# 当直接运行该 python 文件时触发以下代码（被其他文件 import 时不会触发）
if __name__ == "__main0__":
    import uvicorn
    # 启动 Uvicorn 高性能 ASGI Web 服务器
    # host="0.0.0.0" : 允许任何网络 IP（包括 Windows 主机和 Docker 容器）访问
    # port=8000     : 监听 8000 端口
    # reload=True   : 开启代码热重载（修改代码后自动重启服务，方便开发调试）
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)

