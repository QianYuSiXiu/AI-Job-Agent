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
       State 分为两部分：
       1. 业务数据
          保存 Agent 各个节点产生的实际业务结果。
       2. Workflow 控制状态
          保存 Agent 当前执行过程中的控制信息，
          为后续条件路由、异常处理和重试机制提供依据。
       """
    # ==========================================
    # 一、基础输入数据
    # ==========================================

    user_id: str                # 用户 ID，用于定位当前用户的简历知识库
    resume_text: str            # 候选人简历原文
    jd_text: str                # 目标岗位 JD 原文

    # ==========================================
    # 二、Agent 业务处理结果
    # ==========================================

    missing_skills: List[str]               # Node 1 产生的候选人缺失/薄弱技术栈列表。
    retrieved_resume_chunks: str            # Node 2 从 ChromaDB 检索得到的相关简历内容。
    tool_search_results: str                # Node 3 查询得到的技术学习路线或工具结果。
    final_report: str                       # Node 4 最终生成的求职改进与冲刺报告。

    # ==========================================
    # 三、Workflow 控制状态
    # ==========================================

    #后续阶段用于限制节点失败后的最大重试次数，防止 Workflow 出现无限循环。
    retry_count: int        # 当前 Workflow 的重试计数。
    report_valid: bool      # 最终报告是否通过质量检查。

    evaluation_score: int  # Evaluator 对报告质量的评分。
    evaluation_reason: str  # Evaluator 判断报告质量的原因。
    """
    后续阶段由报告检查节点更新，
    并由条件路由节点根据该字段决定：
    合格 -> END
    不合格 -> 重新生成报告
    """

    error_message: str      # 当前 Workflow 最近一次产生的错误信息。
    """
    后续阶段用于：
    1. 保存节点执行失败原因
    2. 辅助条件路由
    3. 调试 Agent Workflow
    4. 后续日志与监控扩展
    """



    # user_id: str                        # 用户id
    # resume_text: str                    # 简历原文
    # jd_text: str                        # 职位描述原文
    # missing_skills: List[str]           # 节点 1 产出：缺失的技术栈列表
    # retrieved_resume_chunks: str        # 节点 2 产出：ChromaDB 向量库检索到的简历片段
    # tool_search_results: str            # 节点 3 产出：Tool 工具查询到的提升资源
    # final_report: str                   # 节点 4 产出：终极评估与冲刺报告


