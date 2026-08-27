"""
文件作用： 实现Agent报告质量评估节点。
在Agent Workflow中：generate_report_node负责生成内容。

但是LLM生成内容存在不确定性。因此增加Evaluator节点：
负责判断：
1. 报告是否覆盖缺失技能
2. 是否结合用户简历
3. 是否给出可执行学习建议
Evaluator输出：
report_valid

供LangGraph Router决定：继续结束 还是 重新生成。

这是Agent区别于普通LLM调用的重要能力。
"""
from app.core.llm import llm_client


def evaluate_report_node(state):
    """
    功能：评估Node4生成的最终报告质量。
    参数：state:当前Agent完整状态。
    使用字段：final_report:Node4生成的报告
    返回：更新State:report_valid:true/false
    """

    print("\n[📍 Node5] 正在评估报告质量...")

    prompt = f"""你是一名严格的软件工程导师。请评估下面这份Java求职学习报告。
    报告内容：{state["final_report"]}
    请按照以下标准评分：
    1. 是否针对JD缺失技能给出学习建议。
    2. 是否结合候选人的真实简历背景。
    3. 是否包含具体可执行的学习路线。

    评分规则：
    90-100:报告优秀，可以直接用于求职规划。
    60-89:报告基本可用，但存在不足。
    低于60:报告质量不足，需要重新生成。

    必须严格返回JSON。
    合格：{{
        "report_valid":true,
        "score":90,
        "reason":"报告覆盖缺失技能，并结合候选人背景给出学习路线"
    }}
    不合格：
    {{
        "report_valid":false,
        "score":50,
        "reason":"缺少Kafka实践方案，没有结合岗位要求"
    }}
    """

    result = llm_client.chat_structured("你是一名职业规划专家",prompt)

    if ("report_valid" not in result
            or
            "score" not in result
            or
            "reason" not in result
    ):
        return {
            "report_valid": False,
            "evaluation_score": 0,
            "evaluation_reason":
                "Evaluator输出格式异常",
            "error_message":
                "Evaluator输出格式异常"
        }

    return {
        "report_valid":
            result["report_valid"],
        "evaluation_score":
            result["score"],
        "evaluation_reason":
            result["reason"]

    }