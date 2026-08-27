# 在这里编写 Systems prompt 提示词工程
"""
【文件作用】：岗位分析业务逻辑处理文件（AI 业务逻辑层 / 提示词工程层）
【核心思想】：将具体业务规则包装为 Prompt，拼接用户动态数据后传给底层 LLM 引擎
"""

from app.core.llm import llm_client
from 旧版本.schemas_0 import JobAnalyzeRequest, JobAnalyzeResponse

SYSTEM_PROMPT = """你是一位拥有 10 年 IT 招聘经验的资深技术专家与求职导师。
你需要对用户提供的【个人简历】与目标【岗位 JD】进行深度对比分析。

请严格遵守以下分析标准：
1. 评估简历与 JD 的技术栈匹配度，打出 0 到 100 之间的整数分数 (match_score)。
2. 找出简历中缺失或弱于 JD 要求的关键技术栈 (missing_skills)。
3. 给出 2-4 条具体、可落地的简历修改与能力提升建议 (suggestions)。

你必须严格输出如下标准的 JSON 格式，绝不能包含 markdown 标记、注释或额外解释：
{
  "match_score": 80,
  "missing_skills": ["Kafka 消息队列", "Redis 缓存击穿处理"],
  "suggestions": [
    "在项目经历中补充使用 Redis 解决高并发缓存击穿的实际案例",
    "建议学习 Kafka 的消息积压处理与重试机制"
  ]
}
"""

# 2. 核心分析函数
def analyze_job_match(payload: JobAnalyzeRequest) -> JobAnalyzeResponse:  # 👈 修复 1：修正返回类型提示为 JobAnalyzeResponse
    """
       【业务流程】：
       1. 提取用户传来的 resume_text 和 jd_text，拼接为完整的 User Prompt。
       2. 调用底层 llm_client 发起大模型思考请求。
       3. 将拿到的结果字典封+装为 JobAnalyzeResponse 数据对象并返回。
       """

    # 步骤 A：拼接用户提示词 (User Prompt)，使用 f-string 将动态数据填入
    user_prompt = (f"【候选人简历】:\n{payload.resume_text}\n"  # 👈 修复 2：修正变量名 user_prompy -> user_prompt
                   f"\n【目标岗位 JD】:\n{payload.jd_text}")

    # 步骤 B：调用底层 LLM 客户端的 chat_structured 方法，获得解析后的字典
    ai_result = llm_client.chat_structured(SYSTEM_PROMPT, user_prompt)

    # 步骤 C：安全提取字典字段，并用 Pydantic 数据模型进行组装
    # .get("key", default) 保证了即便大模型偶尔漏掉某个 key，也不会引发 KeyError 崩掉
    return JobAnalyzeResponse(
        match_score=ai_result.get("match_score", 60),
        missing_skills=ai_result.get("missing_skills", []),
        suggestions=ai_result.get("suggestions", [])
    )