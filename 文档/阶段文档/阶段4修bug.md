我整理成一份**Bug定位交接文档**，只记录这次 Function Calling / Node4 问题，不扩展、不脑补，方便你直接给下一个 AI。

------

# Agent 项目 Node4 Function Calling 调试记录

## 1. 当前项目背景

项目：

**Java求职Agent / LangGraph工作流**

技术：

- LangGraph
- OpenAI SDK
- Function Calling
- LangChain Tool
- ChromaDB RAG
- Qwen/DeepSeek 类模型 API

当前工作流：

```
START
 |
Node1 技能差距分析
 |
Node2 RAG检索简历经验
 |
Node3 Tool查询技术提升方案
 |
Node4 Function Calling生成报告
 |
Node5 Evaluator评估报告
 |
Retry重新生成
 |
END
```

------

# 2. 已完成部分（确认正常）

## Node1

功能：

根据：

- 简历
- JD

分析缺失技术栈。

输出：

```json
{
 "missing_skills":["Redis","Kafka"]
}
```

状态：

✅ 正常

------

## Node2

功能：

根据缺失技能去 ChromaDB 查询候选人相关经历。

日志：

```
查询用户ID:1001
查询内容:
候选人关于Redis,Kafka的相关经验
```

状态：

✅ 正常

------

## Node3

功能：

调用 LangChain Tool：

```python
search_tech_learnings_resources()
```

日志：

```
[🛠️ 工具触发] Agent 正在调用外部工具查询【Redis】的学习路线...

[🛠️ 工具触发] Agent 正在调用外部工具查询【Kafka】的学习路线...
```

状态：

✅ 正常

------

# 3. 问题现象

问题集中在：

```
Node4 generate_report_node
```

之前错误：

```
[Router] Node4生成失败
```

经过排查，不是 workflow 顺序问题。

------

# 4. 第一次错误日志

日志：

```
[📍 Node4] 正在汇总全局State生成报告...

[🤖 AI Function Calling] 正在调用大模型...

Node4 Router检查:

final_report长度:0

error_message:
Node4报告生成失败:list index out of range
```

原因：

```
llm.py
```

原代码：

```python
tool_call = (
response.choices[0]
.message
.tool_calls[0]
)
```

直接取：

```python
tool_calls[0]
```

没有判断：

```python
message.tool_calls
```

为空情况。

------

# 5. 修改后的 Function Calling 调试代码

当前：

```
app/core/llm.py
```

方法：

```python
chat_function_call()
```

增加：

```python
message = response.choices[0].message


print("==============================")
print("Function Calling原始message:")
print(message)
print("==============================")


if not message.tool_calls:
    raise Exception(
        "模型没有触发Function Calling"
    )


tool_call = message.tool_calls[0]

arguments = tool_call.function.arguments


print(arguments)

return json.loads(arguments)
```

作用：

确认：

1. 模型有没有调用函数
2. 调用了哪个函数
3. arguments具体是什么

------

# 6. 第二次定位结果

新的日志：

```
Function Calling tool数量:1

调用函数:
generate_report


Function arguments原文:

{"report":"根据候选人的实际技术提升报告"
```

发现：

Function Calling 已成功。

但是：

arguments 是非法 JSON。

正常：

```json
{
 "report":"根据候选人的实际技术提升报告"
}
```

实际：

```json
{
 "report":"根据候选人的实际技术提升报告"
```

缺少：

```
}
```

导致：

```python
json.loads(arguments)
```

报：

```
Expecting ',' delimiter
```

------

# 7. 根因定位

## 不是以下问题

### ❌ workflow顺序错误

当前：

```
Node1
Node2
Node3
Node4
Node5
```

正确。

------

### ❌ Router错误

Router:

```python
def generate_report_router(state):

    if state.get("error_message"):
        return "fail"

    return "evaluate"
```

逻辑正常。

------

### ❌ tools.py Schema错误

当前：

```python
report_tool_schema={
"type":"function",

"function":{
"name":"generate_report",

"parameters":{
"type":"object",

"properties":{
"report":{
"type":"string"
}
}
}
}
}
```

可以正常触发。

------

# 8. 真正问题

## Function Calling 参数生成被截断

位置：

```
app/core/llm.py

chat_function_call()
```

当前：

```python
response = self.client.chat.completions.create(
    model=self.model,

    messages=...,

    tools=tools,

    tool_choice="required",

    temperature=0.3,

    timeout=120
)
```

缺少：

```python
max_tokens
```

建议增加：

```python
max_tokens=2048
```

------

# 9. JSON解析增强方案

当前：

```python
return json.loads(arguments)
```

存在风险。

修改：

```python
try:

    return json.loads(arguments)

except json.JSONDecodeError as e:

    print(
        "[⚠️ Function Calling JSON解析失败]",
        e
    )

    print(arguments)

    repaired = repair_json(arguments)

    return json.loads(repaired)
```

需要：

```python
from json_repair import repair_json
```

------

# 10. 当前 Function Calling 设计问题

现在：

Function Calling：

```json
{
 "report":"完整技术提升报告"
}
```

让模型：

一次生成：

- 几百字
- 几千字

然后塞进 JSON。

风险：

报告越长：

↓

arguments越长

↓

JSON越容易截断

------

# 11. 推荐后续优化方向

## 当前阶段（小改）

保留：

```
Function Calling生成报告
```

限制：

Node4 Prompt：

增加：

```
报告控制在500字以内
```

tools.py:

修改：

```python
"description":
"生成500字以内Java岗位技术提升报告"
```

------

## 更工程化方案（以后优化）

Function Calling 不负责生成完整报告。

应该返回结构化数据：

例如：

```json
{
"title":"Java技术提升路线",

"missing_skills":[
"Redis",
"Kafka"
],

"learning_plan":[
"学习Redis缓存问题",
"学习Kafka消息可靠性"
],

"project_direction":[
"实现高并发缓存系统"
]
}
```

Python 再拼接最终报告。

原因：

Function Calling适合：

- 参数结构化
- 调用工具
- 返回数据

不适合：

长文本生成。

------

# 12. 当前待修改文件

## 必改

### 1. app/core/llm.py

方法：

```
chat_function_call()
```

修改：

- 增加 max_tokens
- json.loads增加repair_json

------

### 2. app/agent/tools.py

修改：

```python
report_tool_schema
```

增加：

```python
report长度限制描述
```

------

# 13. 不要修改的地方

不要改：

```
workflow.py
```

不要改：

```
State
```

不要改：

```
Router
```

不要改：

```
Node1~Node3
```

目前链路：

```
Node1 ✅
Node2 ✅
Node3 ✅
Node4 Function Calling参数生成 ⚠️
Node5 ❌受Node4影响
```

------

# 最终一句话定位

**当前Bug不是LangGraph工作流问题，而是Node4调用Function Calling时，大模型生成的tool arguments被截断，导致JSON解析失败。修复位置是 `app/core/llm.py -> chat_function_call()`，增加参数长度控制和JSON修复即可。**

------

这份可以直接交给下一个 AI 继续。