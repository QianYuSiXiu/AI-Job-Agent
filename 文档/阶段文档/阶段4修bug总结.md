# 阶段4 Function Calling Bug 复盘总结

> 写给大四求职的自己：这不是一次简单的"改了个 bug"，而是一次完整的排障方法论练习。
> 能把它讲清楚，说明你对 Agent 工程里的 LLM 不确定性、Function Calling、LangGraph 状态机有了真实理解。

---

## 一、背景与问题全景

### 项目
AI 求职 Agent：简历与 JD 智能匹配 → 缺失技能分析 → RAG 检索 → 工具查询学习路线 → 生成技术提升报告 → 报告质量评估（可重试）。

### 技术栈
FastAPI + LangGraph（状态机）+ OpenAI SDK（Function Calling）+ LangChain Tool + ChromaDB（RAG）+ Qwen2.5-7B 大模型 API。

### 工作流
```
START → Node1 技能差距分析 → Node2 RAG检索 → Node3 Tool查询
      → Node4 Function Calling生成报告 → Node5 Evaluator评估 → (合格END / 不合格Retry)
```

### 三个连续 bug 的关系
这次其实是**三个连续 bug**，都集中在 Node4 的 Function Calling：

| 阶段 | Bug | 本质 |
|------|-----|------|
| 第一次（阶段4修bug.md 记录） | 大模型 tool arguments 被截断，JSON 非法 | 输出长度控制缺失 |
| 第二次 | schema 返回 4 个字段，Node4 却还在读旧字段 `report` | 前后契约不一致 |
| 第三次 | arguments 退化成乱码 + 截断复发，`repair_json` 假成功 | 源头参数没修 + 兜底掩盖问题 |

---

## 二、Bug 一：Function Calling 参数被截断（阶段4修bug.md）

### 现象
- 早期报错：`Node4报告生成失败: list index out of range`
- 改进后报错：`Expecting ',' delimiter`，arguments 原文末尾缺了 `}`。

### 定位过程（日志驱动的证据链）
1. 先怀疑 workflow 顺序 → 打印验证 Node1→Node2→Node3→Node4 顺序正确，排除。
2. 再怀疑 Router → `generate_report_router` 逻辑正常，排除。
3. 再怀疑 tool schema → `report_tool_schema` 能正常触发，排除。
4. 最后打印 `message` 和 `arguments` 原文，发现 arguments 是**非法 JSON（被截断）**，锁定根因。

### 根因
`chat_function_call()` 里直接 `tool_calls[0]`：
- 没判空 → `list index out of range`
- `max_tokens` 没设 → 模型生成的长参数被截断 → JSON 缺 `}`

### 修复
- 判断 `message.tool_calls` 是否为空，为空直接抛异常给出明确提示
- 加 `max_tokens` 扩大输出上限
- `json.loads` 失败时用 `json_repair.repair_json()` 自动修复再解析

---

## 三、Bug 二：Schema 与解析逻辑字段不一致

### 现象
日志显示 Function Calling **已经成功**，返回了 4 个字段：
```
{'technical_gap': '...', 'redis_plan': '...', 'kafka_plan': '...', 'project_plan': '...'}
```
但紧接着：
```
[⚠️ Node4] AI未返回有效报告字段
final_report长度: 0
error_message: Node4报告生成结果为空
[Router] Node4生成失败
```

### 根因（契约不一致）
- `tools.py` 的 `report_tool_schema` 已经改成返回 4 个结构化字段（这正是 bug 文档第 11 节推荐的"更工程化方案"）。
- 但 `workflow.py` 的 `generate_report_node` 还在用旧字段名取报告：

```python
report_text = (ai_dict.get("report")          # 模型早就不返回 report 了
               or ai_dict.get("report_summary")
               or ai_dict.get("报告"))
```

取到 `None` → 判失败 → 空报告 → Router 判 fail。

**一句话**：改了"生产者"（schema 让模型产出什么），没同步改"消费者"（Node4 怎么读取），两边对不上。

### 修复
- prompt 对齐：明确要求模型填写 `technical_gap / redis_plan / kafka_plan / project_plan` 四个字段
- Node4 按 4 个字段读取，再 `"\n\n".join()` 拼接成 `final_report`
- 4 个字段**全空才判失败**，缺一两个也能拼出报告，增强容错

---

## 四、Bug 三：退化乱码 + 截断复发 + repair_json 假成功

### 现象
Node4 能拼出报告了（`final_report长度: 256`），但 arguments 原文里全是乱码：

```
{"technical_gap":"...对Redis的缓存击穿D穿透D雪崩的解决方案D布以及布隆过滤器与分布式锁...ISRISRISR...","redis_plan":"Redis孏提升路线包括以下几个 方面：1111111111111D11111DD1111DD1111DDD111DDD11",
```

- `111111...D...`、`和和和`、`ISRISRISR`、`孏` —— 退化出的垃圾 token
- `redis_plan` 在 `DD111` 处**戛然而止**，没有收尾 `}`
- 紧接着 `repair_json` 打印"JSON自动修复成功"，把垃圾包装成了合法 JSON，`redis_plan` 变成了 `1111...DD` 这种**假内容**

### 定位（对照法）
同一个文件里，`chat_structured`（Node1 用，一直正常）和 `chat_function_call`（Node4 用，出错）参数不一致：

| 参数 | `chat_structured`（Node1 ✅） | `chat_function_call`（Node4 ❌） |
|------|------|------|
| `temperature` | `0.5`（从 0.2 调上来破除重复） | `0.1`（太低 → 退化重复） |
| `max_tokens` | `4096` | **没有**（→ 中途截断） |

### 根因
1. `temperature=0.1` 太低 → Qwen2.5-7B 在低温下"贪婪重复上一个 token"，产生 `111...`、`和和和`、`ISRISR` 这类退化乱码（bug 文档第 5 节早已在 `chat_structured` 修过，漏同步到 Function Calling）。
2. 缺 `max_tokens` → 生成到一半被硬截断，arguments 缺结尾。
3. **`repair_json` 是"假成功"**：它只能补 `}`、补引号，**补不回模型根本没生成的内容**。于是垃圾被"修"成合法 JSON，还骗过了 Node4 的 `any()` 判空，硬塞进报告。

### 修复
把 `chat_function_call` 的调用参数和 `chat_structured` 对齐：

```python
temperature=0.5,    # 从 0.1 调到 0.5，破除低温 token 重复
max_tokens=2048,    # 新增，防止 arguments 长文本截断
```

### 核心教训
**兜底（repair_json）不是解药。** 它能救"格式坏"，救不了"内容烂"。真正要治的是源头（温度 + max_tokens），不能让兜底掩盖退化——否则系统会静默地把垃圾当成正常报告输出，这是比报错更危险的失败。

---

## 五、这三个 bug 背后的深层原因

1. **Function Calling 被误用**：一开始让模型"一次生成几百上千字报告再塞进一个 JSON 字段"。报告越长，arguments 越长，越容易截断、越容易触发 JSON 非法。Function Calling 本来的定位是**结构化短参数、调用工具、返回数据**，不是长文本生成。

2. **改了一头忘另一头**：schema 和 Node4 解析逻辑是一对"契约"；`chat_structured` 和 `chat_function_call` 的调用参数也是一对"应该一致的配置"。只改一边，就会静默全链路失败——而且很难发现，因为 Function Calling 明明"成功"了，错在更下游。

3. **缺少防御式编程**：直接 `tool_calls[0]`、直接 `ai_dict.get("report")` 且默认字段存在，没有对"模型不按约定输出"做兜底。LLM 输出天然不确定，防御式写法是 Agent 工程的必修课。

4. **把兜底当成了修复**：给 `repair_json` 之后就觉得"JSON 问题解决了"，却没意识到它只是在垃圾外面套了层合法外壳。真正的 bug 源头（温度/截断）一直没除，换个字段又复发了。

---

## 六、核心经验总结（方法论）

### 1. 日志驱动，先看证据再下结论
不要凭感觉猜"是不是 workflow 顺序错了"。每次怀疑都先打印证据，逐个排除。三次 bug 都是靠打印 `arguments` 原文 / `ai_dict` 最终结果才定位到的。

### 2. 分层排查法
把 Agent 链路拆成独立可验证的层：workflow 顺序 → Router → tool schema → LLM 输出。一层层排除，比"整体瞎猜"快得多。

### 3. 对照法
当同一份代码里有两处"本该一样的逻辑"，一处好一处坏时，直接 diff 两者的参数/字段差异，往往一眼看出问题（Bug 三就是靠对比 `chat_structured` vs `chat_function_call` 秒定位的）。

### 4. 契约一致性
**生产方改了结构，消费方必须同步改。** schema（模型产出什么）和 node 解析（代码读取什么）是一对契约；`chat_structured` 和 `chat_function_call` 的参数配置也该保持一致。改完顺手 `grep` 所有读取方。

### 5. Function Calling 的正确用法
- ✅ 适合：结构化短参数（`{missing_skills: [...], score: 85}`）、触发工具、返回数据
- ❌ 不适合：长文本报告塞进一个字段
- 更工程化：模型只返回结构化字段，Python 再拼接成最终文本

### 6. 防御式编程
- 取 `tool_calls` 前先判空
- 取字段用 `.get()` 并给默认值
- 判空用 `any()` 兜底，而不是假设字段一定存在

### 7. 兜底 ≠ 修复，警惕"假成功"
`repair_json` 能补括号引号，补不回缺失内容。加完兜底后，要问一句："它到底是真的修好了，还是把垃圾包装成了合法输出？" 真正的修复永远在源头。

### 8. 局部重试设计
`retry_report_node` 只重复 Node4，不清空 Node1~Node3 的成果——这是 LangGraph 状态机相比普通 LLM 调用的核心价值：把"哪一步失败就重试哪一步"做成了显式结构。

---

## 七、面试怎么讲（STAR 法则）

### S（背景）
做一个 AI 求职 Agent，用 LangGraph 编排多节点工作流，最后一步用 Function Calling 让大模型生成技术提升报告。

### T（任务）
报告节点反复失败，而且失败形态不断变化：先是 JSON 解析报错，接着"报告为空"，修好之后又出现乱码退化。

### A（行动）
1. 用日志逐层排查（workflow → router → schema → LLM 输出），排除干扰项
2. 定位 Function Calling arguments 被截断 → 加 `max_tokens` + `json_repair` 容错
3. 定位 schema 与解析逻辑字段不一致 → 对齐契约，按 4 个结构化字段拼接报告
4. 定位乱码退化 → 对比同文件的 `chat_structured`，发现 `temperature=0.1` 太低 + 缺 `max_tokens`，统一参数配置
5. 认清 `repair_json` 是"假成功"，把修复落到源头而非兜底

### R（结果）
全链路跑通，报告能稳定生成；并沉淀出一套"排障方法论 + 防御式工程实践"。

### 一句话亮点（简历/面试可直接说）
> "我踩过 LLM 输出不确定性的坑，学会了用日志分层定位、对照法排障、结构化 Function Calling + Python 拼接保证输出稳定，还认清了修复要治源头、不能靠兜底掩盖问题。"

---

## 八、可迁移的工程能力点（简历关键词）

- LLM 输出不确定性治理（JSON 模式、json_repair、max_tokens、temperature、结构化 Function Calling）
- LangGraph 状态机 + 条件路由 + 局部重试
- RAG 检索（ChromaDB）
- Tool Calling（LangChain @tool）
- 防御式编程与日志驱动排障

---

## 最终一句话

**Agent 工程的核心难点不是"能不能调通 LLM"，而是"LLM 输出不确定时，你的系统还能不能稳"。这三个 bug 教会我的就是：用结构化约束对抗不确定性，用防御式兜底保证稳定性，用日志分层定位保证可维护性，以及——永远治源头，别让兜底掩盖问题。**
