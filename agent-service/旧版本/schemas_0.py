from pydantic import BaseModel

"""
【文件作用】：定义接口的入参和出参数据结构（数据契约与强类型校验层）
【设计模式】：类似于 Java 中的 DTO (Data Transfer Object)
【核心技术】：Pydantic 库中的 BaseModel
"""

# 1. 请求数据模型 (Request DTO - 相当于 Java 的 AgentAnalyzeDTO.Request)
class JobAnalyzeRequest(BaseModel):
    """
        【作用】：定义客户端（Java 端或前端）发给 FastAPI 的 JSON 数据格式
        【自动校验机制】：如果外界发来的 JSON 缺少 resume_text 或 jd_text，
                        Pydantic 会自动拦截并返回 HTTP 422 校验错误，防止空指针异常。
        """
    resume_text: str    # 候选人的个人简历纯文本（必填字符串）
    jd_text: str        # 目标岗位的 JD 描述纯文本（必填字符串）

# 2. 响应数据模型 (Response DTO - 相当于 Java 的 AgentAnalyzeDTO.Response)
class JobAnalyzeResponse(BaseModel):
    """
        【作用】：定义 FastAPI 处理完成后，返回给外界的 JSON 数据格式
        【优点】：统一接口返回规范，让 Java 端能够根据确定的字段名提取数据。
     """
    match_score: int             # 匹配度得分（整数，范围：0 - 100）
    suggestions: list[str]       # 针对性的改写与提升建议列表（字符串数组）
    missing_skills: list[str]    # 缺失或较弱的技术栈列表（字符串数组）
