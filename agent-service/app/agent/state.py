"""
【文件作用】：
定义 LangGraph 工作流中的全局共享状态（State）。

【核心概念】：
JobAgentState 是整个 Agent Workflow 的共享数据容器。
每个 Node 从 State 中读取自己需要的数据，
并通过返回字典更新其中对应的字段。
"""
from typing import List, TypedDict


class JobAgentState(TypedDict):
    """
    【状态结构】：
    定义整个 Agent 运行期间需要保存和传递的数据。
    State 分为三部分：
    1. 输入数据：用户提交的原始材料。
    2. 业务处理结果：Agent 各节点产生的实际业务结果。
    3. Workflow 控制状态：控制执行流程，为条件路由、异常处理、
       质量评估和重试机制提供依据。
    """

    # ==========================================
    # 一、基础输入数据
    # ==========================================
    user_id: str                # 用户 ID，用于定位当前用户的简历知识库
    resume_text: str            # 候选人简历原文
    jd_text: str                # 目标岗位 JD 原文

    # ==========================================
    # 二、业务处理结果
    # ==========================================
    missing_skills: List[str]               # Node 1 产生的候选人缺失/薄弱技术栈列表。
    retrieved_resume_chunks: str            # Node 2 从 ChromaDB 检索得到的相关简历内容。
    tool_search_results: str                # Node 3 查询得到的技术学习路线或工具结果。
    final_report: str                       # Node 4 最终生成的求职改进与冲刺报告。

    # ==========================================
    # 三、Workflow 控制状态
    # ==========================================
    retry_count: int        # 当前 Workflow 已发生的重试次数，用于限制最大重试。
    report_valid: bool      # 最终报告是否通过质量检查（由 Evaluator 更新）。
    error_message: str      # 当前 Workflow 最近一次产生的错误信息，辅助 Router 判断。

    # ==========================================
    # 四、Evaluator 评估数据（Retry 反馈闭环用）
    # ==========================================
    evaluation_score: int       # Evaluator 对报告质量的评分（0-100）。
    evaluation_reason: str      # Evaluator 判断报告不合格的原因，回传给生成节点修正。
    missing_points: List[str]   # 报告缺失的要点，供 Retry 时针对性补全。
