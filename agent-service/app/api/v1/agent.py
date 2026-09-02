"""
【模块名称】：Agent 智能体工作流 API 控制器
"""
from fastapi import APIRouter

from app.agent.workflow import job_agent_graph
from app.schemas import AgentWorkflowResponse, AgentWorkflowRequest

router = APIRouter(prefix="/agent", tags=["Agent智能体工作流模块"])

"""
【接口描述】 启动LangGraph多节点工作流，自动执行：技能分析 ➔ 向量检索 ➔ 工具调用 ➔ 终极报告生成
"""
@router.post("/run-workflow",response_model=AgentWorkflowResponse)
def run_workflow(payload: AgentWorkflowRequest):
    # 1. 组装工作流图的初始全局State
    initial_state = {
        # ==========================================
    # 一、用户输入
    # ==========================================
    "user_id": payload.user_id,
    "resume_text": payload.resume_text,
    "jd_text": payload.jd_text,
    # ==========================================
    # 二、业务结果初始化
    # ==========================================
    "missing_skills": [],
    "retrieved_resume_chunks": "",
    "tool_search_results": "",
    "final_report": "",
    # ==========================================
    # 三、Workflow 控制状态初始化
    # ==========================================
    "retry_count": 0,
    "report_valid": False,
    "error_message": "",
    # ==========================================
    # 四、Evaluator 评估数据初始化
    # ==========================================
    "evaluation_score": 0,
    "evaluation_reason": "",
    "missing_points": []
    }

    # 2. 触发LangGraph 工作图执行，运行LangGraph工作流
    final_output_state = job_agent_graph.invoke(initial_state)

    # 3. 从最终的全局State中提取各个节点产出的数据返回
    return AgentWorkflowResponse(
        missing_skills = final_output_state.get("missing_skills",[]),
        retrieved_resume_chunks = final_output_state.get("retrieved_resume_chunks",""),
        tool_search_results = final_output_state.get("tool_search_results",""),
        final_report = str(final_output_state.get("final_report",""))
    )



