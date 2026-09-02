# AI-Job-Agent 项目详细设计文档

> **项目名称：** AI-Job-Agent  
> **项目定位：** 面向求职者的 AI 全流程求职辅助平台  
> **文档版本：** v2.0  
> **文档状态：** 后续开发总设计基线  
> **适用范围：** 阶段 4 收尾至最终项目完成  
> **核心目标：** 在已有 Agent 原型和 LangGraph Workflow 基础上，逐步完成 Agent 工程化、长期记忆、多用户服务、简历管理、岗位匹配、AI 面试、异步任务、可观测性和 Docker 部署。

---

# 目录

1. 项目概述
2. 项目发展背景
3. 项目最终定位
4. 总体建设目标
5. 用户角色与使用场景
6. 总体系统架构
7. 服务职责划分
8. 技术栈设计
9. 项目目录设计
10. 核心数据流
11. AI Agent 总体设计
12. LangGraph Workflow 设计
13. State 设计
14. RAG 系统设计
15. Tool 系统设计
16. Evaluator 设计
17. Retry 与自我修正设计
18. Memory 设计
19. 简历管理系统
20. JD / 岗位分析系统
21. 简历优化系统
22. AI 模拟面试系统
23. Agent Task 任务系统
24. 用户与权限系统
25. Spring Boot 与 Agent Service 通信
26. API 设计原则
27. 数据库设计原则
28. Redis 设计
29. 安全设计
30. Prompt 与模型设计
31. 异常处理设计
32. 日志与可观测性
33. 性能设计
34. 并发设计
35. 文件处理设计
36. Docker 部署设计
37. 测试设计
38. Git 与版本管理
39. 项目阶段总体规划
40. 各阶段详细开发计划
41. 阶段验收标准
42. 后续扩展方向
43. 秋招项目技术亮点
44. 最终项目介绍
45. 项目开发原则

---

# 1. 项目概述

## 1.1 项目名称

**AI-Job-Agent**

中文：

> AI 智能求职辅助平台

---

## 1.2 项目一句话定义

> 一个以求职者个人简历为核心，通过 LLM、RAG、Tool、Memory 和 LangGraph Agent Workflow，为用户提供岗位分析、简历匹配、简历优化和 AI 模拟面试的全流程智能求职辅助平台。

---

## 1.3 项目不是简单的什么

本项目不是：

```text
简单 ChatGPT
```

也不是：

```text
单纯简历生成器
```

也不是：

```text
调用一次 LLM API 的网页
```

而是：

```text
用户数据
   +
岗位数据
   +
个人知识库
   +
Agent Workflow
   +
LLM
   +
Tools
   +
Memory
   +
Evaluator
```

组成的完整 AI 应用系统。

---

# 2. 项目发展背景

本项目经历两个主要版本。

---

## 2.1 第一版：resume-agent

第一版的目标是：

> 验证 Agent 是否能够完成实际求职任务。

主要探索：

```text
LLM
RAG
Tool
Multi-Agent
结构化输出
简历分析
JD匹配
简历生成
```

第一版解决：

> AI 能不能做？

---

## 2.2 第二版：AI-Job-Agent

第二版不再满足于：

```text
AI能跑
```

而是进一步解决：

> 如何把 Agent 做成一个真正可以给其他用户使用的 Web 系统？

因此增加：

```text
Vue3
Spring Boot
FastAPI
LangGraph
数据库
Redis
Memory
Evaluator
Retry
异步任务
权限
日志
Docker
```

第二版解决：

> AI 如何成为一个真正的应用系统？

---

# 3. 项目最终定位

最终项目定位为：

# AI 全流程求职辅助平台

核心业务闭环：

```text
用户
 ↓
个人简历
 ↓
目标岗位
 ↓
岗位分析
 ↓
简历匹配
 ↓
技能差距分析
 ↓
简历优化
 ↓
岗位针对性简历
 ↓
AI 面试准备
 ↓
模拟面试
 ↓
AI 评价
 ↓
发现薄弱点
 ↓
继续训练
```

---

# 4. 总体建设目标

最终系统至少完成以下四个核心业务模块。

## 4.1 简历 × JD 智能匹配

输入：

```text
个人简历
+
目标岗位 JD
```

输出：

```text
岗位核心要求
匹配度
匹配技能
缺失技能
薄弱技能
匹配分析
改进建议
```

---

## 4.2 AI 简历优化

输入：

```text
原始简历
+
目标岗位
+
岗位缺失技能
```

输出：

```text
优化建议
项目描述优化
技能描述优化
STAR表达
岗位针对性简历
```

原则：

> AI 只能优化真实经历，不得凭空创造项目、公司、技术经历。

---

## 4.3 私有简历知识库

用户上传：

```text
PDF / DOCX / TXT
```

经过：

```text
解析
 ↓
文本清洗
 ↓
Chunk
 ↓
Embedding
 ↓
Vector Store
```

形成：

```text
用户个人简历知识库
```

之后 Agent 可以基于用户真实经历回答：

```text
我的 Redis 项目是什么？
我有哪些 Java 项目？
我的项目中有没有使用 Kafka？
我的项目可以怎么回答面试官？
```

---

## 4.4 AI 模拟面试

输入：

```text
用户简历
+
目标岗位 JD
```

系统生成：

```text
岗位相关问题
简历深挖问题
技术基础问题
项目问题
场景问题
```

用户回答后：

```text
回答
 ↓
Evaluator
 ↓
评分
 ↓
问题分析
 ↓
改进建议
 ↓
下一题
```

---

# 5. 用户角色与使用场景

## 5.1 普通用户

主要功能：

```text
注册
登录

个人资料
简历上传
简历管理

JD输入
岗位分析
简历匹配
简历优化

简历知识库
AI问答

AI模拟面试
面试记录
面试评价
```

---

## 5.2 管理员

后续可选。

主要功能：

```text
用户管理
任务监控
Agent运行记录
系统配置
模型配置
Token统计
异常日志
```

注意：

> 管理员不是第一优先级。

只有当核心用户功能稳定以后再做。

---

# 6. 总体系统架构

最终采用：

```text
                    用户
                      │
                      ▼
                ┌───────────┐
                │   Vue3    │
                │ Web 前端  │
                └─────┬─────┘
                      │
                    HTTP
                      │
                      ▼
            ┌────────────────────┐
            │    Spring Boot     │
            │    业务后端         │
            │                    │
            │ 用户管理            │
            │ 简历管理            │
            │ JD管理              │
            │ Task管理            │
            │ 权限                │
            │ 数据持久化           │
            └─────────┬──────────┘
                      │
                   HTTP / SSE
                      │
                      ▼
            ┌────────────────────┐
            │   Python Agent     │
            │     FastAPI        │
            │                    │
            │ LangGraph          │
            │ RAG                │
            │ Tool               │
            │ Memory             │
            │ Evaluator          │
            └─────────┬──────────┘
                      │
          ┌───────────┼───────────┐
          ▼           ▼           ▼
        LLM         VectorDB     Redis
```

---

# 7. 服务职责划分

这是整个项目最重要的架构原则之一。

---

## 7.1 Vue3

负责：

```text
页面展示
用户交互
表单
状态管理
请求发送
结果展示
```

不负责：

```text
LLM调用
数据库操作
Agent逻辑
Prompt
RAG
```

---

## 7.2 Spring Boot

负责：

```text
用户
认证
权限
简历元数据
JD数据
任务
历史记录
数据库
Redis
文件元数据
```

核心原则：

> Spring Boot 是业务系统。

---

## 7.3 FastAPI

负责：

```text
Agent
LLM
RAG
Tool
LangGraph
Evaluator
Memory
```

核心原则：

> Python 是 AI 引擎。

---

## 7.4 LangGraph

负责：

```text
Agent State
Node
Edge
Conditional Routing
Retry
Workflow
```

它不是 LLM。

它负责：

> AI任务怎么执行。

---

# 8. 技术栈设计

## 8.1 前端

```text
Vue 3
TypeScript
Vite
Axios
Element Plus
Pinia
Vue Router
```

---

## 8.2 Java 后端

```text
Java
Spring Boot
Spring Web
MyBatis
MySQL / PostgreSQL
Redis
JWT
Maven
```

---

## 8.3 AI 服务

```text
Python
FastAPI
Pydantic
Uvicorn
LangChain
LangGraph
```

---

## 8.4 AI能力

```text
LLM
Embedding
RAG
Tool Calling
Structured Output
Evaluator
Memory
```

---

## 8.5 向量数据库

当前：

```text
ChromaDB
```

后续如果规模增加：

```text
Qdrant
/
Milvus
```

不为了“生产级”而过早更换。

---

## 8.6 基础设施

```text
Docker
Docker Compose
Nginx
Redis
MySQL/PostgreSQL
```

---

# 9. 项目目录设计

最终推荐：

```text
AI-Job-Agent/
│
├── frontend/
│   └── Vue3
│
├── backend/
│   └── Spring Boot
│
├── agent-service/
│   ├── app/
│   │   │
│   │   ├── api/
│   │   │   └── v1/
│   │   │
│   │   ├── agent/
│   │   │   ├── state.py
│   │   │   ├── workflow.py
│   │   │   ├── evaluator.py
│   │   │   ├── retry.py
│   │   │   ├── memory.py
│   │   │   ├── tools.py
│   │   │   └── agents/
│   │   │
│   │   ├── core/
│   │   │   ├── llm.py
│   │   │   ├── config.py
│   │   │   └── logging.py
│   │   │
│   │   ├── rag/
│   │   │   ├── parser.py
│   │   │   ├── chunker.py
│   │   │   ├── embeddings.py
│   │   │   └── vector_store.py
│   │   │
│   │   ├── services/
│   │   │   ├── analyzer.py
│   │   │   ├── resume_service.py
│   │   │   └── interview_service.py
│   │   │
│   │   ├── schemas.py
│   │   └── main.py
│   │
│   ├── requirements.txt
│   └── Dockerfile
│
├── database/
│   ├── schema.sql
│   └── data.sql
│
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

---

# 10. 核心数据流

最终用户发起一次岗位分析：

```text
Vue
 ↓
Spring Boot Controller
 ↓
Spring Boot Service
 ↓
AgentClient
 ↓
FastAPI
 ↓
LangGraph
 ↓
Node1
 ↓
Node2
 ↓
Node3
 ↓
Node4
 ↓
Evaluator
 ↓
Retry / END
 ↓
FastAPI Response
 ↓
Spring Boot
 ↓
数据库
 ↓
Vue
```

---

# 11. AI Agent 总体设计

Agent 不定义为：

```text
Agent = LLM
```

而定义为：

```text
Agent
=
State
+
Workflow
+
LLM
+
RAG
+
Tools
+
Memory
+
Evaluator
```

---

# 12. LangGraph Workflow 设计

当前阶段 4 的基础 Workflow：

```text
START
  ↓
analyze_skills
  ↓
retrieve_rag
  ↓
call_tools
  ↓
generate_report
  ↓
evaluate_report
  ↓
Conditional Routing
 ┌───────────┴────────────┐
 ↓                        ↓
success                  retry
 ↓                        ↓
END                  generate_report
```

---

## 12.1 Node 1：岗位技能分析

输入：

```text
resume_text
jd_text
```

输出：

```text
missing_skills
```

职责：

> 判断候选人与岗位之间的技能差距。

---

## 12.2 Node 2：RAG

输入：

```text
missing_skills
```

检索：

```text
用户个人简历知识库
```

输出：

```text
retrieved_resume_chunks
```

目的：

> 防止后续 Agent 脱离候选人真实经历。

---

## 12.3 Node 3：Tool

根据缺失技能调用：

```text
学习资源搜索
技术资料搜索
```

输出：

```text
tool_search_results
```

未来可增加：

```text
岗位搜索
GitHub分析
课程搜索
技术文档搜索
```

---

## 12.4 Node 4：报告生成

输入：

```text
missing_skills
retrieved_resume_chunks
tool_search_results
```

输出：

```text
final_report
```

---

## 12.5 Node 5：Evaluator

检查：

```text
完整性
JD相关性
真实性
可执行性
结构
```

输出：

```text
evaluation_score
evaluation_reason
report_valid
```

---

# 13. State 设计

State 分为两类。

---

## 13.1 Business State

```text
user_id
resume_text
jd_text

missing_skills
retrieved_resume_chunks
tool_search_results
final_report
```

---

## 13.2 Control State

```text
retry_count
report_valid
evaluation_score
evaluation_reason
error_message
```

---

## 13.3 最终 State

```python
JobAgentState = {

    # 输入
    "user_id": "",
    "resume_text": "",
    "jd_text": "",

    # 业务数据
    "missing_skills": [],
    "retrieved_resume_chunks": "",
    "tool_search_results": "",
    "final_report": "",

    # Workflow控制
    "retry_count": 0,
    "report_valid": False,
    "evaluation_score": 0,
    "evaluation_reason": "",
    "error_message": ""
}
```

原则：

> State 是 Workflow 内部共享上下文，不等于 HTTP Response。

---

# 14. RAG 系统设计

RAG 目标：

> 让 Agent 使用用户自己的真实经历。

---

## 14.1 文档处理流程

```text
用户上传简历
 ↓
文件解析
 ↓
文本清洗
 ↓
文本切片
 ↓
Embedding
 ↓
Vector Store
```

---

## 14.2 查询流程

```text
用户问题
 ↓
Embedding
 ↓
向量检索
 ↓
Top-K
 ↓
相关简历片段
 ↓
LLM
```

---

## 14.3 用户隔离

这是未来必须解决的问题。

不能：

```text
用户A
 ↓
查询
 ↓
拿到用户B简历
```

所以 Vector Store 必须增加：

```text
user_id
resume_id
```

等 Metadata。

查询时必须：

```text
filter user_id = 当前用户
```

---

# 15. Tool 系统设计

Tool 是 Agent 的外部能力。

当前：

```text
技能学习资源搜索
```

未来：

```text
招聘岗位搜索
GitHub项目分析
技术文档查询
课程推荐
面试题生成
```

Tool 与 Agent 解耦：

```text
Agent
 ↓
Tool
 ↓
External API
```

而不是把所有 HTTP 调用直接写进 Workflow。

---

# 16. Evaluator 设计

Evaluator 是阶段 5 的核心。

它不负责生成报告。

它负责：

> 判断报告质量。

---

## 16.1 Evaluator 输入

```text
JD
简历
missing_skills
final_report
```

---

## 16.2 Evaluator 输出

```json
{
    "score": 85,
    "report_valid": true,
    "reason": "报告基本完整，并且与岗位要求相关"
}
```

---

## 16.3 评价维度

建议：

```text
完整性      20%
JD匹配      30%
真实性      25%
可执行性    15%
表达质量    10%
```

最终：

```text
evaluation_score
```

---

# 17. Retry 与自我修正设计

Retry 不能只是：

```text
失败
 ↓
再调用一次LLM
```

而应该：

```text
Generate
 ↓
Evaluate
 ↓
发现问题
 ↓
evaluation_reason
 ↓
Retry
 ↓
重新生成
```

---

## 17.1 正确的反馈闭环

```text
Node4
 ↓
Evaluator
 ↓
评分：55
 ↓
问题：
“没有结合候选人Redis项目”
 ↓
Retry
 ↓
Node4
 ↓
Prompt加入评估反馈
 ↓
重新生成
```

---

## 17.2 最大重试次数

例如：

```text
MAX_RETRY = 3
```

流程：

```text
retry_count < 3
    ↓
允许Retry

retry_count >= 3
    ↓
终止Workflow
```

防止：

```text
无限循环
```

---

# 18. Memory 设计

Memory 是项目从：

> 一次性 Agent

升级到：

> 长期 AI 求职助手

的关键。

---

## 18.1 短期记忆

LangGraph State：

```text
一次任务生命周期
```

---

## 18.2 长期记忆

数据库：

```text
用户
简历
岗位
分析结果
面试记录
历史反馈
```

Redis：

```text
短期Session
缓存
任务状态
```

---

## 18.3 Memory 内容

未来可以保存：

```text
用户目标岗位
用户技术栈
用户薄弱技能
用户历史简历
用户历史JD
历史面试成绩
历史优化记录
```

---

# 19. 简历管理系统

用户可以：

```text
上传简历
查看简历
修改简历
删除简历
复制简历
创建版本
```

---

## 19.1 简历版本

```text
Resume V1
 ↓
AI优化
 ↓
Resume V2
 ↓
用户修改
 ↓
Resume V3
```

保留历史版本。

---

## 19.2 AI优化原则

禁止：

```text
虚构公司
虚构项目
虚构技术
虚构工作经历
```

允许：

```text
重组表达
STAR优化
技术亮点提取
项目成果强化
JD针对性表达
```

---

# 20. JD / 岗位分析系统

用户输入：

```text
JD
```

系统解析：

```text
岗位名称
技术栈
工作职责
学历要求
经验要求
加分项
```

形成：

```text
JobProfile
```

---

# 21. 简历优化系统

优化过程：

```text
Resume
 +
JobProfile
 +
GapAnalysis
 ↓
AI Optimizer
 ↓
优化建议
 ↓
用户确认
 ↓
新版本 Resume
```

必须支持：

```text
整份优化
单段优化
项目经历优化
技能优化
自我评价优化
```

---

# 22. AI 模拟面试系统

## 22.1 面试流程

```text
选择岗位
 ↓
读取简历
 ↓
读取JD
 ↓
生成面试计划
 ↓
生成问题
 ↓
用户回答
 ↓
Evaluator
 ↓
评分
 ↓
下一题
```

---

## 22.2 问题类型

```text
基础技术题
项目题
简历深挖题
岗位专项题
场景题
行为题
```

---

## 22.3 面试评价

评价：

```text
技术准确性
完整性
表达能力
项目真实性
问题理解
解决思路
```

---

# 23. Agent Task 任务系统

当 Agent 任务越来越复杂后：

```text
同步HTTP请求
```

不再适合。

最终改成：

```text
POST /tasks
 ↓
task_id
 ↓
后台执行
 ↓
查询状态
```

---

## 23.1 Task状态

```text
PENDING
RUNNING
SUCCESS
FAILED
CANCELLED
```

---

## 23.2 Task流程

```text
用户
 ↓
Spring Boot
 ↓
创建Task
 ↓
Agent Service
 ↓
LangGraph
 ↓
结果
 ↓
保存Task
```

---

# 24. 用户与权限系统

最终：

```text
User
 ↓
JWT
 ↓
Spring Security / 权限体系
```

至少：

```text
USER
ADMIN
```

---

# 25. Spring Boot 与 Agent Service 通信

严格保持：

```text
Vue
 ↓
Spring Boot
 ↓
FastAPI
 ↓
LangGraph
```

不要让 Vue 直接访问：

```text
FastAPI
```

---

## 25.1 原因

这样可以：

```text
隐藏AI服务
统一认证
统一权限
统一参数校验
统一日志
统一业务数据
```

---

# 26. API 设计原则

采用：

```text
RESTful
```

例如：

```text
POST   /api/resumes
GET    /api/resumes
GET    /api/resumes/{id}
PUT    /api/resumes/{id}
DELETE /api/resumes/{id}
```

岗位：

```text
POST /api/jobs
GET  /api/jobs
GET  /api/jobs/{id}
```

分析：

```text
POST /api/job-analysis
GET  /api/job-analysis/{id}
```

面试：

```text
POST /api/interviews
GET  /api/interviews
POST /api/interviews/{id}/answers
```

---

# 27. 数据库设计原则

核心表建议：

```text
user
resume
resume_version
job
job_analysis
agent_task
agent_run
interview
interview_question
interview_answer
interview_evaluation
memory
```

---

## 27.1 核心关系

```text
User
 │
 ├── Resume
 │      └── ResumeVersion
 │
 ├── Job
 │      └── JobAnalysis
 │
 ├── AgentTask
 │      └── AgentRun
 │
 └── Interview
        ├── Question
        ├── Answer
        └── Evaluation
```

---

# 28. Redis 设计

Redis 不代替数据库。

主要负责：

```text
Session
缓存
Task状态
限流
短期Memory
分布式锁（未来）
```

例如：

```text
agent:task:{taskId}
user:session:{userId}
rate_limit:{userId}
```

---

# 29. 安全设计

## 29.1 Secret

禁止：

```text
API Key写入Git
数据库密码写入Git
JWT Secret写入Git
```

使用：

```text
.env
环境变量
```

并提供：

```text
.env.example
```

---

## 29.2 用户数据隔离

所有：

```text
Resume
Job
Interview
Memory
Vector Store
```

必须绑定：

```text
user_id
```

---

## 29.3 Prompt Injection

用户上传的：

```text
JD
简历
网页内容
```

都属于：

> 不可信数据。

不能直接当作 System Prompt。

---

# 30. Prompt 与模型设计

Prompt 分为：

```text
System Prompt
User Prompt
Context
Evaluation Feedback
```

---

## 30.1 Prompt 不应该散落

不要：

```text
Node1里一份
Node2里一份
Node3里一份
```

建议后期：

```text
prompts/
├── job_analysis.py
├── resume_optimizer.py
├── evaluator.py
└── interview.py
```

便于：

```text
版本管理
测试
修改
```

---

# 31. 异常处理设计

所有 Agent Node 都应该考虑：

```text
LLM异常
网络异常
Tool异常
RAG异常
JSON异常
超时
空结果
```

统一进入：

```text
error_message
```

但是最终阶段应该进一步升级为：

```text
error_code
error_message
retryable
node_name
trace_id
```

---

# 32. 日志与可观测性

每次 Agent 执行记录：

```text
task_id
user_id
workflow_id
node_name
start_time
end_time
duration
retry_count
status
error
```

进一步记录：

```text
LLM调用次数
Token数量
模型名称
Evaluator评分
```

最终可以统计：

```text
平均耗时
成功率
Retry率
平均评分
Token消耗
```

---

# 33. 性能设计

主要性能瓶颈：

```text
LLM
RAG
文件解析
外部Tool
```

因此：

```text
数据库查询 → 缓存
重复Embedding → 缓存
重复JD分析 → 缓存
长任务 → 异步
```

---

# 34. 并发设计

早期：

```text
单机
```

即可。

后期：

```text
多个Agent Task
```

需要考虑：

```text
任务队列
Redis
Worker
限流
并发控制
```

但不在早期过度设计。

---

# 35. 文件处理设计

支持：

```text
PDF
DOCX
TXT
```

流程：

```text
上传
 ↓
Spring Boot
 ↓
保存文件
 ↓
记录metadata
 ↓
Agent Service
 ↓
解析
 ↓
RAG
```

数据库保存：

```text
file_id
user_id
file_name
file_path
file_type
file_size
create_time
```

实际文件与数据库元数据分离。

---

# 36. Docker 部署设计

最终：

```text
                    Nginx
                      │
             ┌────────┴────────┐
             │                 │
          Vue3             Spring Boot
                               │
                               ▼
                         Agent Service
                               │
                ┌──────────────┼──────────────┐
                ▼              ▼              ▼
              Redis          MySQL          Chroma
                               │
                               ▼
                              LLM
```

---

## 36.1 Docker Compose

最终服务：

```text
frontend
backend
agent-service
mysql
redis
nginx
```

早期也允许：

```text
前端本机
后端本机
Agent本机
MySQL Docker
Redis Docker
```

逐步容器化。

---

# 37. 测试设计

## 37.1 单元测试

测试：

```text
Parser
Chunker
RAG
Tool
Evaluator
Router
```

---

## 37.2 Agent测试

至少测试：

```text
正常输出
LLM异常
JSON异常
RAG为空
Tool失败
Evaluator失败
Retry
最大重试
```

---

## 37.3 接口测试

测试：

```text
正常请求
非法参数
未登录
越权
不存在资源
重复请求
超时
```

---

# 38. Git 与版本管理

采用：

```text
main
```

作为稳定分支。

开发可以：

```text
feature/evaluator
feature/memory
feature/interview
```

每完成一个阶段：

```text
git commit
git tag
```

例如：

```text
v0.4.0
v0.5.0
v0.6.0
```

---

# 39. 项目阶段总体规划

最终开发路线调整为：

```text
阶段0
基础架构与双服务通信
        ↓
阶段1
LLM岗位分析
        ↓
阶段2
RAG个人简历知识库
        ↓
阶段3
LangGraph Workflow
        ↓
阶段4
Workflow工程化
        ↓
阶段5
Evaluator质量评估
        ↓
阶段6
Memory长期记忆
        ↓
阶段7
多用户业务平台
        ↓
阶段8
简历管理与AI优化
        ↓
阶段9
AI模拟面试
        ↓
阶段10
异步Task + SSE
        ↓
阶段11
安全、限流、成本控制
        ↓
阶段12
日志、监控、可观测性
        ↓
阶段13
Docker部署 + 测试 + 最终整合
```

---

# 40. 各阶段详细开发计划

---

# 阶段 4：Workflow 工程化

## 当前目标

将：

```text
固定Pipeline
```

升级为：

```text
状态驱动Workflow
```

完成：

```text
State控制字段
Node输出校验
Conditional Routing
异常处理
Evaluator
Retry
```

---

## 当前阶段重点

### 4-1 State增强

```text
retry_count
report_valid
error_message
evaluation_score
evaluation_reason
```

---

### 4-2 Node输出校验

检查：

```text
字段存在
类型正确
内容非空
```

---

### 4-3 Conditional Routing

实现：

```text
正常 → 下一Node
异常 → fail
```

---

### 4-4 异常处理

统一：

```text
try/except
error_message
```

---

### 4-5 Evaluator

加入：

```text
evaluate_report
```

---

### 4-6 Retry

实现：

```text
Evaluator
 ↓
失败
 ↓
Retry
 ↓
重新生成
```

---

## 阶段 4 最终验收

必须满足：

```text
□ Workflow可以正常执行
□ Node异常不会直接导致服务崩溃
□ Conditional Routing生效
□ Evaluator参与流程
□ Retry参与流程
□ 有最大重试次数
□ Evaluator失败可控
□ Retry能够读取上一轮反馈
□ API返回结构稳定
```

---

# 阶段 5：Evaluator 质量评估

目标：

> 从“有Retry”升级到“有质量控制”。

完成：

```text
Evaluator
评分体系
质量阈值
评估反馈
结构化Evaluation
```

最终：

```text
Generate
 ↓
Evaluate
 ↓
Score
 ↓
Decision
```

---

# 阶段 6：Memory

目标：

> 让 Agent 记住用户。

完成：

```text
用户历史简历
历史JD
历史分析
历史面试
用户薄弱技能
```

设计：

```text
短期Memory
LangGraph State

长期Memory
DB / Redis
```

---

# 阶段 7：多用户 Web 平台

目标：

> 从 Agent Demo 变成真正的 Web 服务。

完成：

```text
User
JWT
Resume
Job
AgentTask
History
```

Spring Boot 正式成为：

> 业务核心。

Python 成为：

> AI核心。

---

# 阶段 8：简历管理 + AI优化

完成：

```text
简历上传
简历解析
简历版本
JD匹配
AI优化
STAR优化
用户确认
```

最终形成：

```text
Resume V1
 ↓
AI
 ↓
Resume V2
```

---

# 阶段 9：AI 模拟面试

完成：

```text
创建面试
 ↓
生成问题
 ↓
用户回答
 ↓
AI评分
 ↓
反馈
 ↓
下一题
```

加入：

```text
简历深挖
JD专项
技术面
行为面
```

---

# 阶段 10：异步 Task + SSE

目标：

解决：

```text
Agent执行时间长
HTTP长期阻塞
```

最终：

```text
POST /tasks
 ↓
task_id
 ↓
后台执行
 ↓
SSE
 ↓
实时进度
```

例如：

```text
10% 简历解析
30% JD分析
50% RAG
70% Tool
85% 报告生成
95% Evaluator
100% 完成
```

---

# 阶段 11：安全与成本控制

完成：

```text
JWT
权限
限流
Token统计
Prompt Injection防护
用户数据隔离
API Key保护
```

---

# 阶段 12：Observability

完成：

```text
Agent Run
Node Run
LLM Call
Token
Retry
Error
Evaluation
```

最终能够回答：

> “为什么这次 Agent 花了 30 秒？”

而不是：

> “不知道，可能 LLM 慢吧。”

---

# 阶段 13：最终整合

完成：

```text
单元测试
接口测试
Agent测试
Docker
README
架构图
API文档
部署文档
项目演示
```

最终形成完整项目。

---

# 41. 阶段验收标准

以后每个阶段不能只以：

> “代码能跑”

作为完成标准。

统一采用：

```text
功能
架构
异常
测试
文档
Git
```

六项验收。

---

## 示例

阶段 5：

```text
□ Evaluator可运行
□ 输出结构化
□ 评分稳定
□ 异常可处理
□ Router读取评分
□ Retry读取反馈
□ 测试通过
□ 文档完成
□ Git提交
```

只有全部满足：

> 阶段完成。

---

# 42. 后续扩展方向

第一版本不要做。

未来可以：

```text
招聘网站岗位抓取
自动投递建议
岗位订阅
岗位推荐
GitHub项目分析
技术栈画像
职业规划
AI简历评分
AI英语面试
语音面试
```

---

# 43. 秋招项目技术亮点

本项目最终重点突出以下技术。

---

## 43.1 Java + Python AI 双服务架构

```text
Spring Boot
+
FastAPI
```

Java：

> 业务系统

Python：

> AI系统

---

## 43.2 LangGraph State Workflow

```text
State
 ↓
Node
 ↓
Conditional Routing
 ↓
Evaluator
 ↓
Retry
```

体现：

> Agent Workflow 工程能力。

---

## 43.3 RAG

```text
用户简历
 ↓
Embedding
 ↓
Vector Store
 ↓
Retriever
 ↓
LLM
```

解决：

> AI 使用用户私有知识的问题。

---

## 43.4 Tool Calling

Agent 可以：

```text
搜索
查询
调用外部能力
```

不是只依赖 LLM 内部知识。

---

## 43.5 Evaluator

不是：

```text
生成完就结束
```

而是：

```text
Generate
 ↓
Evaluate
 ↓
Retry
```

形成质量闭环。

---

## 43.6 Memory

让 Agent：

```text
记住用户
```

而不是每次从零开始。

---

## 43.7 Agent 与业务系统解耦

```text
Spring Boot
        ↓
AI Service
```

可以独立扩展。

---

## 43.8 异步 Agent Task

解决：

```text
长时间AI任务
```

提升实际服务能力。

---

# 44. 最终项目介绍

## 44.1 技术版

> **AI-Job-Agent 是一个基于 Vue3 + Spring Boot + FastAPI + LangGraph 构建的 AI 求职辅助平台。系统采用 Java 业务服务与 Python Agent 服务解耦架构，由 Spring Boot 负责用户、简历、岗位及任务等业务数据管理，Python 服务负责 LLM、RAG、Tool 和 LangGraph Workflow。通过 State 驱动的多节点 Agent Workflow 实现 JD 分析、简历匹配、个人简历知识库检索、岗位针对性简历优化及 AI 模拟面试，并通过 Evaluator、Conditional Routing 和 Retry 构建 Agent 输出质量控制与失败恢复机制，进一步结合 Memory、异步任务、Redis 和 Docker 实现面向多用户的 AI 应用工程化。**

---

## 44.2 面试版

> 我的 AI-Job-Agent 最开始只是一个简历分析 Agent 原型，后来我发现单纯调用大模型很难解决状态管理、异常恢复和多用户使用的问题，所以第二版采用 Spring Boot + FastAPI 双服务架构，把业务系统和 AI 引擎解耦。在 AI 服务内部使用 LangGraph 管理 State 和 Workflow，把 LLM、RAG 和 Tool 组织成多个节点，并加入 Conditional Routing、Evaluator 和 Retry，使 Agent 可以根据执行结果决定继续、失败或重新生成。后续再增加用户长期 Memory、简历版本管理和 AI 模拟面试，把原来的 Agent Demo逐步升级成一个完整的 AI 求职应用。

---

# 45. 项目开发原则

这是后续所有开发必须遵守的最高原则。

---

## 原则 1：不推倒重写

项目演进：

```text
阶段0
 ↓
阶段1
 ↓
阶段2
 ↓
阶段3
 ↓
阶段4
```

后续必须：

```text
在原架构上扩展
```

而不是：

```text
重新创建项目
```

---

## 原则 2：业务系统与 AI 系统解耦

始终保持：

```text
Spring Boot
    ↓
FastAPI
    ↓
LangGraph
```

---

## 原则 3：Agent不是一个文件

Agent：

```text
State
+
Workflow
+
LLM
+
RAG
+
Tool
+
Memory
+
Evaluator
```

---

## 原则 4：LLM负责生成，程序负责控制

例如：

```text
LLM
 ↓
给出评分
 ↓
Python
 ↓
判断是否达到阈值
```

不能让 LLM 独自决定整个系统流程。

---

## 原则 5：失败必须可控

任何外部依赖都可能失败：

```text
LLM
RAG
Tool
Database
Network
```

必须考虑：

```text
异常
 ↓
捕获
 ↓
记录
 ↓
Retry / Fail
```

---

## 原则 6：真实经历优先

简历优化可以：

```text
优化表达
```

不能：

```text
编造经历
```

---

## 原则 7：用户数据必须隔离

任何：

```text
Resume
Memory
RAG
Job
Interview
```

都必须具备用户归属。

---

## 原则 8：先完成核心闭环，再增加高级功能

优先：

```text
简历
 ↓
JD
 ↓
分析
 ↓
优化
 ↓
面试
```

其次：

```text
Memory
异步
监控
部署
```

最后才是：

```text
自动投递
岗位爬取
语音面试
```

---

# 最终项目全景

最终系统应该形成：

```text
                           AI-Job-Agent
                                │
                ┌───────────────┼───────────────┐
                │                               │
           业务系统                         AI系统
                │                               │
          Spring Boot                      FastAPI
                │                               │
       ┌────────┼────────┐              ┌───────┴───────┐
       │        │        │              │               │
      User    Resume    Job          LangGraph        RAG
       │        │        │              │               │
       └────────┼────────┘              │             Chroma
                │                       │
             MySQL                   Tools
                │                       │
             Redis                    Memory
                                        │
                                    Evaluator
                                        │
                                      Retry
                                        │
                                       LLM
                                        │
                         ┌──────────────┼──────────────┐
                         │              │              │
                      JD匹配         简历优化        AI面试
                         │              │              │
                         └──────────────┼──────────────┘
                                        │
                                  求职闭环完成
```

最终用户看到的不是：

> “这是一个 LangGraph Demo。”

而是：

> **“这是一个可以帮助我准备求职的 AI 助手。”**

而面试官看到的则应该是：

> **“这是一个具备 Java 后端工程能力，同时具备 LLM、RAG、Agent Workflow 和 AI 应用工程能力的完整项目。”**

---

# 项目最终目标

```text
第一版
Agent Prototype
       ↓
证明 AI 能完成任务
       ↓
第二版
AI-Job-Agent
       ↓
证明 Agent 可以工程化
       ↓
最终
AI 求职辅助平台
       ↓
证明：
Java后端
+
AI Agent
+
RAG
+
LLM
+
Web系统
+
工程化
```

**最终项目不是“做更多 Agent”，而是把一个 Agent 原型真正做成一个可以让真实用户持续使用的 AI 求职产品。**