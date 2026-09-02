"""
文件作用： 实现Agent报告质量评估节点。
在Agent Workflow中：generate_report_node负责生成内容。

但是LLM生成内容存在不确定性。因此增加Evaluator节点：
负责判断：
1. 报告是否覆盖缺失技能
2. 是否结合用户简历
3. 是否给出可执行学习建议

Evaluator输出（结构化）：
    report_valid   报告是否合格
    score          评分（0-100）
    reason         评分原因
    missing_points 报告缺失的要点（供 Retry 反馈给生成节点）

供LangGraph Router决定：继续结束 还是 重新生成。

这是Agent区别于普通LLM调用的重要能力。
"""
from app.core.llm import llm_client


def evaluate_report_node(state):
    """
    功能：评估Node4生成的最终报告质量。
    参数：state:当前Agent完整状态。
    使用字段：
        resume_text      候选人简历（判断真实性）
        jd_text          目标岗位JD（判断相关性）
        missing_skills   缺失技能（判断完整性）
        final_report     Node4生成的报告
    返回：更新State:
        report_valid / evaluation_score / evaluation_reason / missing_points
    """

    print("\n[📍 Node5] 正在评估报告质量...")

    prompt = f"""你是一名严格的软件工程导师。请评估下面这份Java求职学习报告。

    候选人在简历中描述的经历：
    {state.get('resume_text', '')[:800]}

    目标岗位JD要求：
    {state.get('jd_text', '')[:800]}

    此前分析出的缺失技能：
    {state.get('missing_skills', [])}

    报告内容：
    {state["final_report"]}

    请按照以下5个维度评分：
    1. 完整性：是否覆盖主要缺失技能。
    2. JD相关性：是否针对目标岗位。
    3. 真实性：是否结合候选人真实简历经历。
    4. 可执行性：建议是否可以实际执行。
    5. 表达质量：是否清晰、有结构。

    评分规则：
    90-100:报告优秀，可以直接用于求职规划。
    60-89:报告基本可用，但存在不足。
    低于60:报告质量不足，需要重新生成。

    必须严格返回JSON。
    合格示例：
    {{
        "score": 90,
        "report_valid": true,
        "reason": "报告覆盖缺失技能，并结合候选人背景给出学习路线",
        "missing_points": []
    }}
    不合格示例：
    {{
        "score": 50,
        "report_valid": false,
        "reason": "缺少Kafka实践方案，没有结合岗位要求",
        "missing_points": ["Kafka消息可靠性实践", "Redis项目经历"]
    }}
    """

    try:
        result = llm_client.chat_structured("你是一名职业规划专家", prompt)
    except Exception as e:
        # 阶段4-4：Evaluator 本身调用失败也不能让整个 Workflow 崩溃，
        # 写入 error_message，交给 Router 决定重试还是失败。
        return {
            "report_valid": False,
            "evaluation_score": 0,
            "evaluation_reason": f"Evaluator调用失败:{str(e)}",
            "missing_points": [],
            "error_message": f"Evaluator调用失败:{str(e)}"
        }

    if ("report_valid" not in result
            or "score" not in result
            or "reason" not in result
    ):
        return {
            "report_valid": False,
            "evaluation_score": 0,
            "evaluation_reason": "Evaluator输出格式异常",
            "missing_points": [],
            "error_message": "Evaluator输出格式异常"
        }

    # 结构化输出并做基础类型兜底（LLM 可能把 bool 返回成字符串）
    score = int(result.get("score", 0))

    report_valid_raw = result.get("report_valid")
    if isinstance(report_valid_raw, str):
        report_valid_raw = report_valid_raw.strip().lower() == "true"
    report_valid_raw = bool(report_valid_raw)

    # 一致性兜底：LLM 可能返回"score=6 却 valid=true"的矛盾结果。
    # 评分规则规定 <60 判为不合格需重写，因此以 score 为唯一判定依据，
    # 避免把截断/垃圾报告误判为合格。
    report_valid = score >= 60
    if report_valid_raw != report_valid:
        print(f"[⚠️ Evaluator] report_valid({report_valid_raw}) 与 score({score}) 矛盾，"
              f"已按 score 修正 report_valid={report_valid}")

    missing_points = result.get("missing_points", [])
    if isinstance(missing_points, str):
        missing_points = [missing_points]
    if not isinstance(missing_points, list):
        missing_points = []

    return {
        "report_valid": report_valid,
        "evaluation_score": score,
        "evaluation_reason": str(result.get("reason", "")),
        "missing_points": missing_points
    }
