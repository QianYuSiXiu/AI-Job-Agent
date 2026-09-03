# AI-Job-Agent Vue 前端详细设计文档

## 一、文档概述

### 1.1 项目名称

AI-Job-Agent —— AI 智能求职 Agent 平台

### 1.2 当前前端建设目标

当前后端已经完成：

- FastAPI Agent 服务
- LangGraph Agent Workflow
- 简历 RAG 知识库
- JD / 简历技能分析
- RAG 简历问答
- Agent 工作流统一 API

因此当前 Vue 前端阶段不应该一开始就做成复杂的“完整求职平台”，而应该优先完成：

> **AI Agent 核心能力的 Web 可视化验证。**

也就是让普通用户可以通过浏览器：

1. 上传自己的简历；
2. 将简历与目标岗位 JD 输入系统；
3. 运行 Agent Workflow；
4. 查看 Agent 分析出的缺失技能；
5. 查看 RAG 检索结果；
6. 查看 Tool 搜索结果；
7. 查看最终求职分析报告；
8. 针对自己的简历进行 AI 问答。

---

# 二、当前后端接口分析

## 2.1 后端总体 API 结构

当前 FastAPI 使用统一 API Router：

```text
FastAPI
│
├── /health
│
└── /api/v1
    │
    ├── /job
    │
    ├── /rag
    │   ├── /upload-resume
    │   └── /query
    │
    └── /agent
        └── /run-workflow
```

FastAPI 主入口通过：

```text
app.include_router(api_router, prefix="/api/v1")
```

统一挂载 API，因此 Vue 前端调用时应以 `/api/v1` 作为统一业务 API 前缀。

---

# 三、当前前端阶段的核心页面

当前 Vue 第一阶段建议只建设两个核心页面：

```text
Vue 前端
│
├── AI 求职分析
│
└── 简历 AI 问答
```

对应：

| 页面 | 后端接口 | 作用 |
|---|---|---|
| AI 求职分析 | POST `/api/v1/agent/run-workflow` | 执行完整 Agent Workflow |
| 简历 AI 问答 | POST `/api/v1/rag/query` | 基于用户简历进行 RAG 问答 |
| 简历上传 | POST `/api/v1/rag/upload-resume` | 将 PDF 简历写入向量知识库 |
| 服务状态 | GET `/health` | 判断 Agent 服务是否在线 |

---

# 四、Vue 技术选型

当前阶段采用：

```text
Vue 3
Vite
JavaScript
Axios
Vue Router
CSS
```

暂时不强制加入：

```text
TypeScript
Pinia
Element Plus
ECharts
SSE
WebSocket
```

原因是当前阶段的主要目标不是堆前端技术，而是：

> **先把 Agent 后端能力完整跑通，并形成可操作的 Web 产品闭环。**

后续如果进入用户系统、登录认证、复杂状态管理阶段，再引入 Pinia 等技术。

---

# 五、前端目录设计

建议当前项目结构：

```text
AI-Job-Agent/
│
├── agent-service/
│   └── app/
│
└── vue/
    │
    ├── public/
    │
    ├── src/
    │   │
    │   ├── api/
    │   │   ├── agent.js
    │   │   ├── rag.js
    │   │   └── job.js
    │   │
    │   ├── views/
    │   │   ├── JobAnalysis.vue
    │   │   └── ResumeChat.vue
    │   │
    │   ├── components/
    │   │   ├── JobInputForm.vue
    │   │   ├── SkillGapPanel.vue
    │   │   ├── ResumeContextPanel.vue
    │   │   ├── ToolResultPanel.vue
    │   │   ├── FinalReportPanel.vue
    │   │   ├── RagQuestionInput.vue
    │   │   └── RagAnswerPanel.vue
    │   │
    │   ├── router/
    │   │   └── index.js
    │   │
    │   ├── App.vue
    │   └── main.js
    │
    ├── package.json
    └── vite.config.js
```

---

# 六、前端 API 层设计

前端不能在 Vue 页面中直接大量写 Axios 请求。

应该采用：

```text
Vue 页面
   ↓
api/*.js
   ↓
FastAPI
```

这样可以将：

> UI 展示逻辑

与：

> HTTP 通信逻辑

进行分离。

---

# 七、Agent API 设计

文件：

```text
src/api/agent.js
```

负责：

```text
POST /api/v1/agent/run-workflow
```

当前后端的请求模型为：

```text
AgentWorkflowRequest
```

包含：

```text
user_id
resume_text
jd_text
```



因此前端请求对象应该严格对应：

```text
{
    user_id,
    resume_text,
    jd_text
}
```

不能擅自增加后端目前不存在的字段。

---

# 八、Agent Workflow 返回数据

当前后端定义：

```text
AgentWorkflowResponse
```

返回：

```text
missing_skills
retrieved_resume_chunks
tool_search_results
final_report
```



因此前端第一阶段应该围绕这四个结果设计。

---

# 九、AI 求职分析页面

页面：

```text
src/views/JobAnalysis.vue
```

路由：

```text
/analysis
```

页面定位：

> AI 求职分析主页面。

---

# 十、AI 求职分析页面布局

建议整体采用：

```text
┌──────────────────────────────────────────────┐
│              AI Job Agent                    │
├──────────────────────────────────────────────┤
│                                              │
│  用户 ID                                     │
│  ┌────────────────────────────────────────┐  │
│  │ user001                               │  │
│  └────────────────────────────────────────┘  │
│                                              │
│  我的简历                                    │
│  ┌────────────────────────────────────────┐  │
│  │                                        │  │
│  │       简历文本输入区域                 │  │
│  │                                        │  │
│  └────────────────────────────────────────┘  │
│                                              │
│  目标岗位 JD                                 │
│  ┌────────────────────────────────────────┐  │
│  │                                        │  │
│  │       JD 输入区域                       │  │
│  │                                        │  │
│  └────────────────────────────────────────┘  │
│                                              │
│              [开始 AI 分析]                  │
│                                              │
├──────────────────────────────────────────────┤
│              Agent 分析结果                  │
├──────────────────────────────────────────────┤
│                                              │
│  缺失技能                                    │
│  ┌────────────────────────────────────────┐  │
│  │ Java   Redis   Docker                  │  │
│  └────────────────────────────────────────┘  │
│                                              │
│  简历 RAG 检索结果                            │
│  ┌────────────────────────────────────────┐  │
│  │ ...                                    │  │
│  └────────────────────────────────────────┘  │
│                                              │
│  Tool 搜索结果                               │
│  ┌────────────────────────────────────────┐  │
│  │ ...                                    │  │
│  └────────────────────────────────────────┘  │
│                                              │
│  最终分析报告                                │
│  ┌────────────────────────────────────────┐  │
│  │ ...                                    │  │
│  └────────────────────────────────────────┘  │
│                                              │
└──────────────────────────────────────────────┘
```

---

# 十一、JobInputForm 组件

文件：

```text
components/JobInputForm.vue
```

负责用户输入。

包含：

### 1. user_id

类型：

```text
input
```

用途：

> 区分不同用户的简历数据。

当前 RAG 接口也明确使用 `user_id` 进行用户简历隔离。

---

### 2. resume_text

类型：

```text
textarea
```

用于输入：

> 用户完整简历文本。

---

### 3. jd_text

类型：

```text
textarea
```

用于输入：

> 目标岗位 JD。

---

### 4. 分析按钮

点击：

```text
开始 AI 分析
```

触发：

```text
agentApi.runWorkflow()
```

---

# 十二、前端输入校验

调用后端之前，前端应该进行基础校验：

```text
user_id 是否为空
resume_text 是否为空
jd_text 是否为空
```

如果为空：

```text
不发送请求
直接提示用户完善输入
```

这样可以减少无效 HTTP 请求。

但是：

> 前端校验不能代替后端 Pydantic 校验。

FastAPI 当前使用 Pydantic 定义请求 DTO，因此后端仍然是最终的数据格式校验层。

---

# 十三、SkillGapPanel

文件：

```text
components/SkillGapPanel.vue
```

负责展示：

```text
missing_skills
```

数据类型：

```text
string[]
```

当前后端明确将其定义为字符串数组。

前端建议使用：

```text
技能标签
```

展示。

例如：

```text
Java
Redis
Docker
MyBatis
Spring Boot
```

不要把它设计成复杂图表。

当前后端没有返回技能匹配度百分比，也没有返回技能权重，因此不能在前端自行制造：

```text
Java：95%
Redis：72%
Docker：40%
```

---

# 十四、ResumeContextPanel

文件：

```text
components/ResumeContextPanel.vue
```

展示：

```text
retrieved_resume_chunks
```

这是 Agent Workflow 中 RAG 阶段返回的简历上下文。

UI 设计：

```text
┌───────────────────────────────┐
│ 简历知识库召回                 │
├───────────────────────────────┤
│                               │
│ 召回内容                       │
│                               │
│ XXX 项目……                    │
│                               │
│ XXX 技术栈……                  │
│                               │
└───────────────────────────────┘
```

重点：

> 这个区域应该强调“AI 使用了哪些简历内容”。

这对于项目展示非常重要，因为它可以直观看出：

```text
用户简历
 ↓
向量检索
 ↓
相关简历片段
 ↓
Agent
```

而不是简单调用一次大模型。

---

# 十五、ToolResultPanel

文件：

```text
components/ToolResultPanel.vue
```

展示：

```text
tool_search_results
```

由于当前接口直接返回字符串：

```text
tool_search_results: str
```

因此当前阶段不需要设计复杂的 Tool 数据表格。

可以采用：

```text
可折叠文本区域
```

展示工具搜索结果。

例如：

```text
┌───────────────────────────────┐
│ 岗位相关信息                   │
├───────────────────────────────┤
│                               │
│ 搜索结果……                    │
│                               │
└───────────────────────────────┘
```

---

# 十六、FinalReportPanel

文件：

```text
components/FinalReportPanel.vue
```

负责展示：

```text
final_report
```

这是整个 Agent Workflow 最终产出的核心结果。

建议占据页面最大视觉区域。

结构：

```text
AI 求职分析报告

一、岗位匹配情况

……

二、当前技能差距

……

三、简历优化建议

……

四、学习建议

……
```

注意：

> 前端不要假设 `final_report` 一定是固定 JSON 结构。

当前后端定义它就是：

```text
str
```

因此第一阶段按照 Markdown / 普通文本展示即可。

---

# 十七、Agent Workflow 状态设计

前端应该维护：

```text
loading
error
result
```

而不是复制整个 LangGraph State。

当前后端内部 State 已经包含：

```text
retry_count
report_valid
error_message
evaluation_score
evaluation_reason
missing_points
```

但是当前 API Response 并没有把这些字段返回给前端。

因此：

> Vue 第一阶段不能依赖这些字段。

前端只处理：

```text
missing_skills
retrieved_resume_chunks
tool_search_results
final_report
```

这样可以保持：

```text
Agent 内部 State
        ↓
API Response DTO
        ↓
Vue
```

三个层次之间的职责分离。

---

# 十八、Workflow Loading 状态

用户点击：

```text
开始 AI 分析
```

之后：

```text
loading = true
```

按钮变成：

```text
AI 正在分析...
```

并禁止重复点击。

请求结束：

```text
loading = false
```

---

# 十九、Workflow 错误处理

前端至少处理三类错误。

### 第一类：网络错误

例如：

```text
FastAPI 没有启动
```

提示：

```text
Agent 服务连接失败，请确认后端服务是否启动。
```

---

### 第二类：HTTP 错误

例如：

```text
422
500
```

根据错误类型提示用户。

---

### 第三类：业务结果异常

例如：

```text
final_report 为空
```

可以提示：

```text
Agent 未生成有效分析结果，请重新尝试。
```

---

# 二十、RAG 简历上传页面/区域

当前 RAG API 已经提供：

```text
POST /api/v1/rag/upload-resume
```

其作用是：

```text
PDF 简历
 ↓
读取文件
 ↓
parse_pdf_and_split
 ↓
简历切片
 ↓
add_resume_chunks
 ↓
ChromaDB
```

后端接口明确要求：

```text
user_id
file
```

并且 `user_id` 和文件分别通过 Form / File 接收。

---

# 二十一、简历上传 UI

建议在：

```text
ResumeChat.vue
```

顶部提供：

```text
我的简历知识库

用户 ID：
[ user001 ]

上传简历：
[ 选择 PDF ]

[ 上传并建立知识库 ]
```

上传成功后：

```text
简历解析成功，已生成 X 个向量切片
```

后端当前确实会返回：

```text
status
message
```

其中 message 会告诉用户生成了多少个向量切片。

---

# 二十二、ResumeChat 页面

文件：

```text
src/views/ResumeChat.vue
```

路由：

```text
/resume-chat
```

页面定位：

> 简历 AI 问答。

---

# 二十三、ResumeChat 页面布局

建议：

```text
┌──────────────────────────────────────────────┐
│              简历 AI 助手                    │
├──────────────────────────────────────────────┤
│                                              │
│ 用户 ID：[ user001 ]                         │
│                                              │
│ 简历知识库                                   │
│ [选择 PDF] [上传简历]                        │
│                                              │
├──────────────────────────────────────────────┤
│                                              │
│ 用户问题                                     │
│ ┌────────────────────────────────────────┐   │
│ │ 我的项目中使用 Redis 解决了什么问题？ │   │
│ └────────────────────────────────────────┘   │
│                                              │
│              [AI 回答]                       │
│                                              │
├──────────────────────────────────────────────┤
│ AI 回答                                      │
│ ┌────────────────────────────────────────┐   │
│ │ ……                                     │   │
│ └────────────────────────────────────────┘   │
│                                              │
├──────────────────────────────────────────────┤
│ RAG 召回上下文                               │
│ ┌────────────────────────────────────────┐   │
│ │ ……                                     │   │
│ └────────────────────────────────────────┘   │
│                                              │
└──────────────────────────────────────────────┘
```

---

# 二十四、RAG API

文件：

```text
src/api/rag.js
```

包含两个核心方法：

```text
uploadResume()
queryResume()
```

---

# 二十五、RAG Query 请求

当前后端：

```text
POST /api/v1/rag/query
```

请求：

```text
{
    user_id,
    question
}
```



因此 Vue 页面只需要维护：

```text
user_id
question
```

---

# 二十六、RAG Query 返回

返回：

```text
{
    answer,
    retrieved_context
}
```



前端对应：

```text
RagAnswerPanel
```

展示：

```text
AI 回答
```

以及：

```text
RAG 实际召回内容
```

---

# 二十七、RAG 页面最重要的产品价值

不要只展示：

```text
AI 回答
```

还应该展示：

```text
召回上下文
```

因为这可以证明：

> AI 的回答不是单纯依靠模型记忆，而是基于用户自己的简历知识库生成。

这也是这个项目区别于简单：

```text
ChatGPT + Prompt
```

的重要展示点。

---

# 二十八、服务健康状态

当前 FastAPI 已经提供：

```text
GET /health
```

返回：

```text
{
    "status": "ok",
    "service": "agent-engine"
}
```



因此 Vue 可以在顶部增加：

```text
Agent Service ● 在线
```

请求：

```text
GET /health
```

如果失败：

```text
Agent Service ● 离线
```

---

# 二十九、路由设计

当前阶段：

```text
/
```

进入：

```text
/analysis
```

主要路由：

```text
/analysis
```

AI 求职分析

```text
/resume-chat
```

简历 AI 问答

后续可以扩展：

```text
/resume
/jobs
/interview
/profile
/settings
```

但当前阶段不实现。

---

# 三十、App.vue 页面结构

整体：

```text
App.vue
│
├── 顶部导航
│
├── Agent Service 状态
│
└── RouterView
```

顶部导航：

```text
AI 求职分析
简历 AI 问答
```

---

# 三十一、前端状态管理原则

当前阶段不使用 Pinia。

原因：

当前两个核心页面之间没有复杂共享状态。

例如：

```text
JobAnalysis
```

只需要：

```text
input
loading
result
error
```

而：

```text
ResumeChat
```

只需要：

```text
user_id
question
answer
retrieved_context
loading
error
```

因此直接使用：

```text
Vue Composition API
```

即可。

---

# 三十二、数据流设计

## 32.1 AI 求职分析

完整数据流：

```text
用户输入
   ↓
JobInputForm
   ↓
JobAnalysis.vue
   ↓
agent.js
   ↓
POST /api/v1/agent/run-workflow
   ↓
FastAPI
   ↓
LangGraph
   ↓
Node1
技能分析
   ↓
Node2
RAG
   ↓
Node3
Tool
   ↓
Node4
报告生成
   ↓
Evaluator / Retry
   ↓
AgentWorkflowResponse
   ↓
Vue
   ↓
结果展示
```

---

# 三十三、RAG 数据流

```text
用户上传 PDF
   ↓
Vue
   ↓
POST /api/v1/rag/upload-resume
   ↓
FastAPI
   ↓
PDF Parser
   ↓
文本切片
   ↓
ChromaDB
```

查询：

```text
用户提问
   ↓
Vue
   ↓
POST /api/v1/rag/query
   ↓
ChromaDB
   ↓
Top-K 简历片段
   ↓
LLM
   ↓
answer
   +
retrieved_context
   ↓
Vue
```

---

# 三十四、组件之间的职责

| 组件 | 职责 |
|---|---|
| JobAnalysis.vue | 页面级状态与业务编排 |
| JobInputForm.vue | 用户输入 |
| SkillGapPanel.vue | 缺失技能展示 |
| ResumeContextPanel.vue | RAG 内容展示 |
| ToolResultPanel.vue | Tool 结果展示 |
| FinalReportPanel.vue | 最终报告展示 |
| ResumeChat.vue | RAG 页面级状态 |
| RagQuestionInput.vue | 用户问题输入 |
| RagAnswerPanel.vue | AI 回答及召回上下文展示 |

核心原则：

> 页面负责业务状态，组件负责 UI 展示。

---

# 三十五、第一阶段暂不实现的内容

为了避免前端过度设计，以下内容暂时不实现。

### 1. 登录注册

当前 Agent API 仍然直接使用：

```text
user_id
```

因此暂时不建立完整用户认证体系。

---

### 2. JWT

当前 Agent Service API 没有实现 JWT 认证。

因此 Vue 不应该伪造：

```text
Authorization: Bearer xxx
```

---

### 3. Pinia

当前状态复杂度不足以支撑。

---

### 4. SSE

当前：

```text
run-workflow
```

是同步 HTTP 请求：

```text
job_agent_graph.invoke(initial_state)
```

后端当前并没有 SSE API。

因此第一阶段直接使用：

```text
Axios + POST
```

等待完整结果。

---

### 5. Evaluator 可视化

当前 State 内部确实存在：

```text
evaluation_score
evaluation_reason
missing_points
```

但是当前 `AgentWorkflowResponse` 没有返回这些字段。

所以当前 Vue 不展示：

```text
Evaluator 得分
Retry 次数
Evaluator 原因
```

等后续后端明确扩展 Response 后再做。

---

# 三十六、CORS 处理

Vue 开发服务器一般运行：

```text
localhost:5173
```

FastAPI：

```text
localhost:8000
```

属于不同 Origin。

因此前后端联调时需要处理 CORS。

当前 `main.py` 中只有：

```text
FastAPI
api_router
health
```

没有看到 CORS Middleware。

因此在正式联调之前，需要在 FastAPI 增加允许 Vue 开发服务器访问的 CORS 配置。

这属于：

> 前后端集成层适配。

不会改变 Agent Workflow 本身。

---

# 三十七、Axios 基础配置

建议统一设置：

```text
baseURL
timeout
```

例如：

```text
http://localhost:8000
```

业务 API 再拼接：

```text
/api/v1
```

最终：

```text
POST /api/v1/agent/run-workflow
POST /api/v1/rag/query
POST /api/v1/rag/upload-resume
GET /health
```

这样以后部署 Docker 时，只需要修改：

```text
API_BASE_URL
```

而不需要修改所有页面。

---

# 三十八、开发环境配置

建议使用：

```text
.env.development
```

维护：

```text
VITE_API_BASE_URL
```

例如：

```text
http://localhost:8000
```

代码中不要把：

```text
http://localhost:8000
```

散落在每个 Vue 页面。

---

# 三十九、错误处理统一原则

Axios 请求应该统一处理：

```text
成功
 ↓
返回 data

失败
 ↓
HTTP Error
 ↓
统一转换
 ↓
页面展示
```

页面不应该直接依赖 Axios 原始错误对象。

例如最终页面只需要：

```text
errorMessage
```

而不是：

```text
error.response.data.detail
```

到处重复处理。

---

# 四十、UI 设计原则

当前项目不是普通后台管理系统，因此视觉上应该突出：

> AI Agent 产品感。

建议：

### 主色

使用：

```text
蓝 / 紫
```

等 AI 产品常见视觉体系。

### 卡片化

将：

```text
技能缺口
RAG 检索
Tool 搜索
最终报告
```

拆成独立卡片。

### 层次

推荐：

```text
输入
 ↓
分析过程
 ↓
最终结果
```

而不是简单把所有内容堆在一起。

---

# 四十一、AI 求职分析页面用户流程

用户第一次使用：

```text
进入 /analysis
        ↓
输入 user_id
        ↓
输入简历
        ↓
输入目标 JD
        ↓
点击“开始 AI 分析”
        ↓
按钮进入 loading
        ↓
Agent Workflow 执行
        ↓
获得结果
        ↓
显示技能缺口
        ↓
显示 RAG 召回内容
        ↓
显示 Tool 结果
        ↓
显示最终分析报告
```

---

# 四十二、RAG 页面用户流程

```text
进入 /resume-chat
        ↓
输入 user_id
        ↓
上传 PDF 简历
        ↓
后端解析
        ↓
生成向量切片
        ↓
写入 ChromaDB
        ↓
上传成功
        ↓
输入问题
        ↓
发送 RAG Query
        ↓
向量检索 Top-3
        ↓
LLM 生成回答
        ↓
展示 AI 回答
        ↓
展示召回上下文
```

---

# 四十三、第一阶段开发顺序

不要同时开发所有页面。

推荐按照下面顺序：

## Step 1：初始化 Vue

完成：

```text
Vue 3
Vite
Axios
Vue Router
```

---

## Step 2：建立 API 层

先完成：

```text
agent.js
rag.js
```

---

## Step 3：完成 Agent Workflow 页面

先实现：

```text
JobAnalysis.vue
```

只追求：

```text
输入
 ↓
请求
 ↓
返回
 ↓
展示
```

---

## Step 4：拆分结果组件

再拆：

```text
SkillGapPanel
ResumeContextPanel
ToolResultPanel
FinalReportPanel
```

---

## Step 5：实现 RAG 页面

完成：

```text
ResumeChat.vue
```

---

## Step 6：实现简历上传

完成：

```text
PDF
 ↓
FormData
 ↓
upload-resume
```

---

## Step 7：增加健康检查

顶部增加：

```text
Agent Service 在线
```

---

## Step 8：统一异常处理

最后处理：

```text
网络错误
422
500
空结果
超时
```

---

# 四十四、第一阶段验收标准

完成后必须能够实现：

### Agent Workflow

```text
□ Vue 可以打开
□ 输入 user_id
□ 输入简历
□ 输入 JD
□ 点击分析
□ 请求 FastAPI
□ Agent Workflow 成功执行
□ 返回 missing_skills
□ 返回 retrieved_resume_chunks
□ 返回 tool_search_results
□ 返回 final_report
□ 前端正常展示
```

### RAG

```text
□ 上传 PDF
□ user_id 正确提交
□ PDF 成功解析
□ ChromaDB 成功写入
□ 输入问题
□ RAG Query 成功
□ 获得 answer
□ 获得 retrieved_context
□ 前端正常展示
```

### 服务状态

```text
□ /health 正常
□ Vue 可以检测 Agent 服务状态
```

---

# 四十五、当前阶段最终架构

完成之后整体结构为：

```text
                       用户
                        │
                        ▼
                ┌───────────────┐
                │   Vue 3 前端   │
                └───────┬───────┘
                        │
            ┌───────────┴───────────┐
            │                       │
            ▼                       ▼
      Agent Workflow             RAG API
            │                       │
            ▼                       ▼
        LangGraph               ChromaDB
            │                       │
     ┌──────┼──────┐                │
     ▼      ▼      ▼                ▼
   Skill   RAG    Tool             LLM
     │      │      │                │
     └──────┴──────┴────────────────┘
                    │
                    ▼
               最终 AI 结果
                    │
                    ▼
                  Vue
```

---

# 四十六、与当前后端代码的对应关系

最终前后端关系严格保持：

```text
Vue
 │
 ├── /api/v1/agent/run-workflow
 │       ↓
 │   AgentWorkflowRequest
 │       ↓
 │   AgentWorkflowResponse
 │
 ├── /api/v1/rag/upload-resume
 │       ↓
 │   user_id + PDF
 │
 ├── /api/v1/rag/query
 │       ↓
 │   RagQueryRequest
 │       ↓
 │   RagQueryResponse
 │
 └── /health
         ↓
     服务状态
```

其中 Agent API 当前明确是：

```text
POST /agent/run-workflow
```

由于主应用统一增加：

```text
/api/v1
```

所以最终访问路径为：

```text
POST /api/v1/agent/run-workflow
```

 

RAG 同理：

```text
POST /api/v1/rag/upload-resume
POST /api/v1/rag/query
```



---

# 四十七、这一阶段的核心设计思想

当前 Vue 前端开发不是单纯：

> “给 Python Agent 套一个网页”。

而是把已经完成的 Agent 后端能力转化成一个真正可以操作的产品界面。

核心链路：

```text
用户输入
   ↓
Vue
   ↓
HTTP API
   ↓
Agent Workflow
   ↓
State
   ↓
RAG / Tool / LLM
   ↓
Evaluator / Retry
   ↓
API Response
   ↓
Vue
   ↓
用户看到最终结果
```

因此这一阶段的重点不是前端页面数量，而是：

> **把 Agent 的核心能力形成完整的用户闭环。**

---

# 四十八、后续前端扩展路线

当前第一阶段完成后，可以继续：

### 前端阶段 2：用户体系

```text
登录
注册
JWT
用户信息
```

### 前端阶段 3：简历管理

```text
简历上传
简历列表
简历版本
简历删除
简历重新解析
```

### 前端阶段 4：AI 简历优化

```text
JD
 ↓
技能差距
 ↓
AI 修改建议
 ↓
简历优化
```

### 前端阶段 5：AI 模拟面试

```text
选择岗位
 ↓
AI 出题
 ↓
用户回答
 ↓
AI 评价
 ↓
下一题
 ↓
最终面试报告
```

### 前端阶段 6：平台化

```text
Dashboard
用户中心
简历中心
岗位中心
AI 分析
AI 问答
AI 模拟面试
```

---

# 四十九、当前版本的开发边界

当前版本明确做到：

> **Vue3 + Axios + Router + Agent Workflow + RAG + 简历上传 + 健康检查**

暂时不做：

> 登录、JWT、Pinia、SSE、复杂 Dashboard、模拟面试、简历在线编辑器。

这样可以保证前端开发与当前 Agent 后端的实际完成度严格匹配，不会出现：

```text
前端页面已经设计了十几个功能
但是后端根本没有对应 API
```

的问题。

---

# 五十、最终阶段目标

完成本阶段后，项目应该从：

```text
一个可以通过 Swagger 调用的 Agent 服务
```

升级成：

```text
一个可以通过浏览器直接使用的 AI 求职 Agent 产品。
```

用户不需要理解：

```text
FastAPI
LangGraph
ChromaDB
RAG
Tool
Evaluator
```

只需要：

```text
上传简历
+
输入 JD
+
点击分析
```

即可得到：

```text
技能差距
+
简历相关知识检索
+
岗位相关搜索
+
最终求职分析报告
```

同时还可以通过：

```text
简历 AI 问答
```

直接询问自己的项目、技术栈和经历。

这才是当前 Vue 前端阶段真正需要完成的产品闭环。