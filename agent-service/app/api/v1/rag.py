"""
【模块名称】：RAG 向量知识库 API 控制器
【对应概念】：相当于 Spring Boot 中的 RagController (@RestController)
"""

from fastapi import APIRouter,UploadFile,File,Form

from app.api.v1.job import router
from app.core.llm import llm_client
from app.rag.vector_store import add_resume_chunks, search_resume_context
from app.schemas import RagQueryResponse,RagQueryRequest
from app.rag.parser import parse_pdf_and_split

# 创建子路由实例，统一步骤前缀为 /rag
router = APIRouter(prefix="/rag",tags=["RAG简历知识库"])

@router.post("/upload-resume")
async def upload_resume(
        user_id :str = Form(...),
        file: UploadFile = File(...)
):
    """
    【接口描述】：上传 PDF 简历文件，解析文本、进行重叠切片，并写入 ChromaDB 向量数据库
    【最终访问路径】：POST /api/v1/rag/upload-resume
    """
    contents = await file.read()
    chunks = parse_pdf_and_split(contents)
    add_resume_chunks(user_id,chunks)
    return {
        "status": "success",
        "message": f"简历解析成功，已生成{len(chunks)}个向量切片"
    }

@router.post("/query",response_model=RagQueryResponse)
def query_resume_rag(payload:RagQueryRequest):
    """
        【接口描述】：基于向量余弦相似度召回简历上下文，并由大模型回答候选人项目细节
        【最终访问路径】：POST /api/v1/rag/query
    """
    # 1. 余弦相似度召回top3的简历文本切片
    context = search_resume_context(payload.user_id,payload.question,top_k=3)

    # 2. 明确输出 JSON 格式 {"answer": "..."}
    system_prompt = (
        "你是一位智能求职助手。请严格根据下面给出的候选人【简历参考片段】回答问题。\n"
        "你必须输出如下标准的 JSON 格式：\n"
        '{\n  "answer": "这里写你的详细解答"\n}\n\n'
        f"【简历参考片段】:\n{context}"
    )
    # 3. 发送给大模型进行精准推理
    ai_dict = llm_client.chat_structured(system_prompt,payload.question)
    answer_text = ai_dict.get("answer") or str(ai_dict)

    return RagQueryResponse(
        answer=answer_text,
        retrieved_context=context
    )












