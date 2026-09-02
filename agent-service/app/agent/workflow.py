"""
【文件作用】 编写LangGraph节点逻辑并编排成工作流图(Nodes, Edges, StateGraph)
"""

import json

from langgraph.graph import StateGraph,START,END

from app.agent.state import JobAgentState
from app.agent.tools import (search_tech_learnings_resources,report_tool_schema)
from app.core.llm import llm_client
from app.rag.vector_store import search_resume_context
from app.agent.evaluator import evaluate_report_node

# 阶段4-6：报告最大重试次数，防止 Evaluator 一直不合格导致无限循环 / Token 浪费
MAX_RETRY = 2

# ==========================================
# 通用校验函数
# ==========================================
def validate_result(result: dict,required_fields: list):
    """
    校验节点输出结果。
    result:
        Node调用LLM后返回的数据
    required_fields:
        当前节点必须存在的字段
    返回:
        True  输出正常
        False 输出异常
    """
    if not isinstance(result, dict):
        return False
    for field in required_fields:
        if field not in result:
            return False
    return True


# ==========================================
# 1. 定义工作流中的 4 个节点处理函数 (Nodes)
# ==========================================
# 【节点1】 对比简历与JD，找出缺失的关键技术栈
def analyze_skills_node(state: JobAgentState):
    print("\n[📍 Node 1] 正在对比简历与JD找出缺失技能...")

    prompt = (
        f"""你是一名资深Java技术面试官。请分析候选人的简历和目标岗位JD，找出候选人缺少的关键技术栈。
    简历：{state['resume_text']}岗位JD：{state['jd_text']}
    要求：
    1. 只分析技术技能差距。
    2. 不要生成简历。
    3. 不要输出解释文字。
    4. 必须严格返回JSON。

    返回格式必须完全如下：
    {{"missing_skills":["Redis","Kafka"]}}
    如果没有缺失技能：返回：{{"missing_skills":[]}}
    """
    )

    # ai_dict = llm_client.chat_structured("你是一名资深技术专家",prompt)
    try:
        ai_dict = llm_client.chat_structured("你是一名资深技术专家",prompt)
    except Exception as e:
        return {
            "missing_skills": [],
            "error_message":
                f"Node1调用LLM失败:{str(e)}"
        }


    if not validate_result(ai_dict,["missing_skills"]):
        return {
            "missing_skills": [],
            "error_message":
            "Node1技能分析输出格式异常"
        }
    return {
        "missing_skills":ai_dict["missing_skills"],
        "error_message":""
    }
# ==========================================
# 增加Router节点 Node1执行完成后的路由判断，根据技能分析结果决定：
# 正常 --> 进入RAG检索 ； 异常 --> 结束流程
# ==========================================
def analyze_skills_router(state: JobAgentState):
    if state.get("error_message"):
        print("[Router] Node1异常，结束流程")
        return "fail"
    return "retrieve_rag"



# 【节点2】 去chromaDB向量库检索匹配的详细简历切片
def retieve_rag_node(state: JobAgentState):
    print("\n[📍 Node 2] 正在去 ChromaDB 向量库检索...")
    query = (
        f"候选人关于"
        f"{','.join(state['missing_skills'])}"
        f"的相关经验")
    # 调用阶段2写的ChromaDB余弦相似度检索函数
    # context = search_resume_context(state["user_id"],query,top_k=2)
    try:
        context = search_resume_context(state["user_id"],query,top_k=2)
    except Exception as e:
        return {
            "retrieved_resume_chunks": "",
            "error_message":f"Node2 RAG检索失败:{str(e)}"
        }


    # 这里不是LLM，所以不用validate_result()，只检查context
    if not context:
        return {
            "retrieved_resume_chunks":"",
            "error_message":"Node2 RAG检索结果为空"
        }
    return {
        "retrieved_resume_chunks":context,
        "error_message": ""
    }
# 增加router
def retrieve_rag_router(state: JobAgentState):
    if state.get("error_message"):
        print("[Router] RAG异常")
        return "fail"
    return "search_tools"



# 【节点3】 针对缺失技能，主动触发tool工具查询突破方案
def search_tools_node(state: JobAgentState):
    print("\n[📍 Node 3] 正在触发Tool工具查询...")
    tool_outputs=[]
    # 遍历节点1，找出缺失的技能，依次触发工具
    for skill in state["missing_skills"]:
        # res = search_tech_learnings_resources.invoke(skill)
        try:
            res = search_tech_learnings_resources.invoke(skill)
        except Exception as e:
            return {
                "tool_search_results": "",
                "error_message":f"Node3 Tool调用失败:{str(e)}"
            }
        tool_outputs.append(res)

    result="\n".join(tool_outputs)
    if not result:
        return {
            "tool_search_results":"",
            "error_message":"Node3 Tool查询结果为空"
        }
    return {
        "tool_search_results":result,
        "error_message": ""
    }
# 新增router
def search_tools_router(state: JobAgentState):
    if state.get("error_message"):
        print("[Router] Tool异常")
        return "fail"
    return "generate_report"

"""
根据Evaluator结果决定下一步。true:报告合格，结束 ； false:报告不合格
阶段4-6接Retry
"""
def evaluate_report_router(state):
    """
    Evaluator结果路由。
    true: 报告通过，结束。
    false: 判断是否还有重试次数（retry_count < MAX_RETRY）。
    """
    if state.get("report_valid"):
        return "success"
    retry_count = state.get("retry_count", 0)
    if retry_count < MAX_RETRY:
        return "retry"
    return "fail"

"""
Retry节点。真正失败重来的是报告生成质量，所以只需要重复Node4，这就是局部重试
    功能：
    1. 增加retry_count
    2. 清空旧报告
    3. 保存失败原因
    然后重新进入Node4生成。
"""
def retry_report_node(state):
    print("\n[🔄 Retry] 正在重新生成报告...")
    return {
        "retry_count":state.get("retry_count",0) + 1,
        "final_report":"",
        "report_valid":False
    }



# 【节点4】 汇总所有节点的中间结果，生成最终评估报告
def generate_report_node(state: JobAgentState):
    print("\n[📍 Node4] 正在汇总全局State生成报告...")

    # 阶段4-6 自我修正：把上一轮 Evaluator 的失败原因回传给生成节点，
    # 让第二次生成能针对性地修正，而不是无脑重试。
    feedback = ""
    if state.get("evaluation_reason"):
        feedback = (
            "\n\n【上一轮报告评估反馈】\n"
            f"不合格原因：{state.get('evaluation_reason', '')}\n"
            f"缺失要点：{state.get('missing_points', [])}\n"
            "请针对以上问题重点修正，再重新生成报告。"
        )

    prompt = f"""
    你是一名资深Java职业规划导师, 请根据以下信息生成候选人的技术提升报告。

    候选人缺失技能：{state['missing_skills']}
    简历相关经历：{state['retrieved_resume_chunks']}
    技术学习建议：{state['tool_search_results']}{feedback}

    要求：
    1. 必须结合候选人真实经历。
    2. 必须针对Java开发岗位。
    3. 内容不要空泛，每个字段都要有具体、可执行的内容。
    4. 禁止输出占位符，例如：xxx、根据候选人实际经历、D 等。
    5. 必须调用 generate_report 函数，并完整填写以下4个字段：
        - technical_gap：当前技术差距分析（候选人相对 JD 在 Redis、Kafka 上的短板）
        - redis_plan：Redis 学习提升路线
        - kafka_plan：Kafka 学习提升路线
        - project_plan：项目实践建议（通过什么项目补齐上述短板）
    """
    # ai_dict = llm_client.chat_structured("你是一位顶级职业导师",prompt)
    try:
        ai_dict = llm_client.chat_function_call(
            "你是一位顶级职业导师" , prompt , tools=[report_tool_schema])
        print("Node4 Function Calling返回:")
        print(ai_dict)
    except Exception as e:
        return {
            "final_report": "",
            "error_message":f"Node4报告生成失败:{str(e)}"
        }
    #=========================
    # 关键修复：tool schema 现在返回 4 个结构化字段，
    # 这里按字段名读取，再拼接成最终报告（对应 bug 文档第 11 节“更工程化方案”）。
    technical_gap = str(ai_dict.get("technical_gap") or "").strip()
    redis_plan = str(ai_dict.get("redis_plan") or "").strip()
    kafka_plan = str(ai_dict.get("kafka_plan") or "").strip()
    project_plan = str(ai_dict.get("project_plan") or "").strip()

    # 4 个字段全为空才判定失败；否则即使缺一两个字段也尽量拼出报告
    if not any([technical_gap, redis_plan, kafka_plan, project_plan]):
        print("[⚠️ Node4] AI未返回有效报告字段")
        print("Node4 AI最终解析结果:")
        print(ai_dict)
        return {
            "final_report": "",
            "error_message":
                "Node4报告生成结果为空"
        }

    sections = []
    if technical_gap:
        sections.append(f"【当前技术差距分析】\n{technical_gap}")
    if redis_plan:
        sections.append(f"【Redis学习提升路线】\n{redis_plan}")
    if kafka_plan:
        sections.append(f"【Kafka学习提升路线】\n{kafka_plan}")
    if project_plan:
        sections.append(f"【项目实践建议】\n{project_plan}")

    report_text = "\n\n".join(sections)

    return {
        "final_report": report_text,
        "error_message": ""
        }
# 找不到错误，更改成：
# def generate_report_router(state):
#     if state.get("error_message"):
#         print("[Router] Node4生成失败")
#         return "fail"
#     return "evaluate"
def generate_report_router(state):
    print("Node4 Router检查:")
    print("final_report长度:",len(state.get("final_report","")))
    print("error_message:",state.get("error_message"))
    if state.get("error_message"):
        print("[Router] Node4生成失败")
        return "fail"
    return "evaluate"




# ==========================================
# 2. 编排工作流有向图 (StateGraph)
# ==========================================
# 实例化有向图，绑定全局状态类 JobAgentState
builder = StateGraph(JobAgentState)

# 添加节点
builder.add_node("analyze_skills",analyze_skills_node)
builder.add_node("retrieve_rag",retieve_rag_node)
builder.add_node("search_tools",search_tools_node)
builder.add_node("generate_report",generate_report_node)
builder.add_node("evaluate_report",evaluate_report_node)
builder.add_node("retry_report",retry_report_node)

# 添加边
builder.add_edge(START, "analyze_skills")
# builder.add_edge("analyze_skills", "retrieve_rag")
# 新代码含义：参数1表示：哪个节点执行完后要判断； 参数2表示：调用哪个判断函数
# 参数3表示：值映射，Router函数返回什么，就指向哪个（如return retrieve_rag，则指向冒号后面的）
builder.add_conditional_edges("analyze_skills",
    analyze_skills_router,{"retrieve_rag":"retrieve_rag",  "fail":END}
)

# builder.add_edge("retrieve_rag", "search_tools")
builder.add_conditional_edges("retrieve_rag",
    retrieve_rag_router,{"search_tools":"search_tools",  "fail":END}
)

# builder.add_edge("search_tools", "generate_report")
builder.add_conditional_edges("search_tools",
    search_tools_router,{"generate_report":"generate_report",  "fail":END}
)

# builder.add_edge("generate_report","evaluate_report")
builder.add_conditional_edges("generate_report",
    generate_report_router,{"evaluate":"evaluate_report","fail":END}
)

builder.add_conditional_edges("evaluate_report",
    evaluate_report_router,{"success":END,"retry":"retry_report","fail":END}
)

builder.add_edge("retry_report","generate_report")

# 编译生成可执行的Agent状态图对象
job_agent_graph = builder.compile()

