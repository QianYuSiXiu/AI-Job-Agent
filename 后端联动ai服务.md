# Java Spring Boot 与 Python Agent 服务通信架构

## 一、背景定位

当前项目：

**AI求职Agent系统**

开发背景：

- 计算机专业大四
- Java全栈开发经验
- 技术栈：
  - Spring Boot
  - Vue3
  - Docker

目标：

使用已有Java后端能力，结合Python AI生态，开发企业级Agent应用。

核心思想：

> Spring Boot负责业务系统，Python负责AI Agent能力，两者通过API进行通信。

------

# 二、整体系统架构

```text
                    用户

                     |

                  Vue3前端

                     |

              Spring Boot后端

                     |

        ----------------------------

        |                          |

   业务服务                    AI服务

        |                          |

 MySQL / Redis              FastAPI服务

                                   |

                           ----------------

                           |              |

                      LangGraph        RAG

                           |              |

                          LLM        向量数据库
```

------

# 三、为什么采用Java + Python架构？

## 1. Python AI生态更成熟

目前主流Agent框架：

```text
LangChain

LangGraph

LlamaIndex

Transformers

PyTorch
```

主要优先支持Python。

------

## 2. Java更适合企业业务系统

Spring Boot优势：

- 用户管理
- 权限控制
- 业务逻辑
- 数据库操作
- 微服务架构

因此企业常见模式：

```text
Java业务系统

+

Python AI服务
```

------

# 四、服务通信方式

本质：

Spring Boot通过HTTP调用FastAPI。

类似：

传统：

```text
用户服务

↓

订单服务
```

现在：

```text
Spring Boot

↓

Python Agent服务
```

------

# 五、FastAPI Agent服务示例

## 1. 创建AI服务

目录：

```text
agent-service

├── main.py

├── agent

├── rag

└── tools
```

------

## 2. FastAPI接口

main.py：

```python
from fastapi import FastAPI
from pydantic import BaseModel


app = FastAPI()


class JobRequest(BaseModel):

    resume:str

    jd:str



@app.post("/agent/analyze")
def analyze(request:JobRequest):

    result={

        "score":85,

        "suggestion":
        "加强Redis和微服务经验"

    }


    return result
```

启动：

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

服务地址：

```text
http://localhost:8000/agent/analyze
```

------

# 六、Spring Boot调用FastAPI

## 请求流程

```text
Vue3

↓

Spring Boot

↓

FastAPI

↓

LangGraph Agent

↓

LLM

↓

返回结果
```

------

## Java调用示例

```java
@RestController
@RequestMapping("/job")
public class JobController {


    private final RestTemplate restTemplate;


    @PostMapping("/analyze")
    public Object analyze(
        @RequestBody JobRequest request
    ){

        String url =
        "http://localhost:8000/agent/analyze";


        return restTemplate.postForObject(
            url,
            request,
            Object.class
        );

    }

}
```

------

# 七、AI求职Agent服务拆分

## Spring Boot负责内容

------

## 1. 用户系统

例如：

user表：

```text
id

username

password

create_time
```

功能：

- 注册
- 登录
- JWT认证

------

## 2. 简历管理

resume表：

```text
id

user_id

file_url

create_time
```

功能：

- 上传简历
- 保存简历信息

------

## 3. 求职任务管理

job_task：

```text
id

user_id

jd

result
```

功能：

保存：

- JD分析记录
- 面试记录
- 优化结果

------

# 八、Python Agent负责内容

## 1. 简历分析Agent

输入：

```json
{
 "resume":"xxx",
 "jd":"xxx"
}
```

输出：

```json
{
 "match":85,

 "missing":[
    "Kafka",
    "Redis"
 ],

 "suggestion":[
    "增加项目经验"
 ]
}
```

------

## 2. 面试Agent

输入：

```text
目标岗位JD
```

输出：

```text
面试问题列表

参考答案

评价标准
```

------

## 3. RAG知识库

Python负责：

```text
PDF

↓

文本解析

↓

文本切片

↓

Embedding

↓

向量数据库

↓

检索

↓

LLM生成答案
```

------

# 九、Docker部署架构

docker-compose：

```yaml
services:


 frontend:

    image: vue-app

    ports:
      - 80:80



 backend:

    image: springboot-app

    ports:
      - 8080:8080



 agent:

    image: fastapi-agent

    ports:
      - 8000:8000



 postgres:

    image: postgres



 redis:

    image: redis



 milvus:

    image: milvus
```

------

# 十、Docker内部通信

生产环境：

```text
Spring Boot

↓

http://agent:8000

↓

FastAPI
```

注意：

不要使用：

```text
localhost:8000
```

因为：

容器之间localhost代表当前容器。

------

# 十一、Agent任务异步化

如果任务耗时：

例如：

- 简历解析
- 多Agent分析
- 大量文档处理

不要：

```text
请求

↓

等待30秒

↓

返回
```

推荐：

```text
Spring Boot

↓

消息队列

↓

Agent Worker

↓

执行任务

↓

保存结果
```

------

## 可选技术

消息队列：

```text
Redis Queue

RabbitMQ

Kafka
```

------

# 十二、最终推荐架构

```text
                     Vue3

                       |

                 Spring Boot

                       |

          ----------------------------

          |                          |

      用户业务                 Agent Gateway

                                      |

                                  FastAPI

                                      |

                                LangGraph

                                      |

              -------------------------------

              |                             |

             RAG                         Tools

              |                             |

          Milvus                    招聘搜索API

                                      |

                                     LLM
```

------

# 十三、学习实施顺序

## 第一步（1天）

完成：

Spring Boot调用FastAPI Demo

目标：

理解Java和Python通信。

------

## 第二步（2-3天）

完成：

FastAPI调用大模型API

实现：

```text
用户输入

↓

LLM

↓

返回回答
```

------

## 第三步

接入：

LangGraph

实现：

第一个Agent工作流。

------

## 第四步

加入：

- 简历解析
- RAG
- Tool Calling
- Multi-Agent

------

# 十四、项目最终能力

完成后，你具备：

## 后端能力

- Spring Boot企业开发
- REST API设计
- Docker部署

## AI能力

- LLM调用
- RAG系统
- LangGraph Agent
- Tool Calling
- Multi-Agent

最终定位：

> Java全栈开发能力 + Python Agent工程能力 + AI应用开发能力。

这是目前国内AI应用开发岗位非常匹配的技术组合。