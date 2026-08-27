"""
    【文件作用】 定义AGent可以主动调用的外部工具函数（Tools）
    【核心技术】 LangChain @tool 装饰器
"""

from langchain_core.tools import tool

@tool
def search_tech_learnings_resources(skill:str) -> str:
    """
     【工具描述】 输入技术栈名称（如redis等），查询该技术栈的学习提升路线与解决方案建议
     【重要提示】 @tool 装饰器上的函数注释会被大模型自动读取，大模型根据注释决定何时调用本工具
    """
    print(f"\n[🛠️ 工具触发] Agent 正在调用外部工具查询【{skill}】的学习路线...")

    # 模拟外部API/知识库查询
    resources = {
        "Kafka": "【Kafka 提升方案】推荐学习消息积压排查、重复消费幂等性处理以及 ISR 副本机制。",
        "Redis": "【Redis 提升方案】推荐学习缓存击穿/穿透/雪崩的三大解决方案，以及布隆过滤器与分布式锁实战。",
        "Docker": "【Docker 提升方案】推荐学习 Dockerfile 优化分层、Docker Compose 多容器编排与 Bridge 网络桥接。"
    }
    return resources.get(skill,f"【{skill} 提升方案】建议阅读官方文档，结合实际项目完成高并发场景下的实践。")

# ==========================================
# Node4 专用 Function Calling 工具
# 提供给 OpenAI SDK
# ==========================================
report_tool_schema = {
"type":"function",
"function":{"name":"generate_report",
            "description":"生成求职技术分析报告",
            "parameters":{
                "type":"object",
                "properties":{
                    "technical_gap":{
                        "type":"string"
                    },
                    "redis_plan":{
                        "type":"string"
                    },
                    "kafka_plan":{
                        "type":"string"
                    },
                    "project_plan":{
                        "type":"string"
                    }
                },
                "required":[
                    "technical_gap",
                    "redis_plan",
                    "kafka_plan",
                    "project_plan"
                ]
            }
        }
}
